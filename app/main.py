"""FastAPI entry point: uvicorn app.main:app --host 0.0.0.0 --port 8000."""

from collections import Counter
from contextlib import asynccontextmanager
import logging
import re
import threading
import time
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import ROOT, Settings
from app.core.security import authorize
from app.services.knowledge import KnowledgeService

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Upload helpers
# ---------------------------------------------------------------------------
UPLOAD_EXTENSIONS = {".md", ".markdown", ".txt", ".pdf", ".docx"}
MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB per file
VALID_ACCESS_LEVELS = {"EMPLOYEE", "MANAGER", "AI_ENGINEER", "DEVOPS", "SECURITY", "ADMIN"}
DEPARTMENT_FOLDERS = {
    "HR": "hr",
    "Engineering": "engineering",
    "Security": "security",
    "DevOps": "devops",
    "AI & ML": "ai_ml",
}
DEPARTMENT_PREFIXES = {
    "HR": "hr",
    "Engineering": "eng",
    "Security": "sec",
    "DevOps": "dev",
    "AI & ML": "ai",
}


def _slugify(text: str) -> str:
    """Convert text to a slug suitable for document IDs and filenames."""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40] or "doc"


def _title_from_filename(filename: str) -> str:
    """Derive a human-readable title from a filename."""
    stem = re.sub(r"\.[^.]+$", "", filename)
    return re.sub(r"[_-]+", " ", stem).strip().title() or "Untitled"


def _build_markdown(document_id, title, department, access_level, body):
    """Wrap plain text in Markdown with YAML front matter."""
    return (
        f"---\n"
        f"document_id: {document_id}\n"
        f"title: {title}\n"
        f"department: {department}\n"
        f"section: {title}\n"
        f"document_type: guide\n"
        f"version: 1.0\n"
        f"access_level: {access_level}\n"
        f"---\n\n"
        f"# {title}\n\n{body}\n"
    )


class QueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=1, max_length=2000)

    @field_validator("query")
    @classmethod
    def strip_query(cls, value):
        if not value.strip():
            raise ValueError("Please enter a question.")
        return value.strip()


class Source(BaseModel):
    document_id: str
    title: str
    department: str
    section: str
    version: str
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]
    grounded: bool
    verification_reason: str
    mode: Literal["local", "groq"]
    route: str
    retry_count: int
    latency_ms: float


def create_app(settings=None):
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(application):
        application.state.knowledge = KnowledgeService(settings)
        application.state.query_slots = threading.BoundedSemaphore(settings.query_limit)
        yield

    application = FastAPI(title="TechNova AI", version="1.0.0", lifespan=lifespan)
    application.state.settings = settings

    @application.get("/health", tags=["System"])
    def health():
        return {"status": "ok"}

    @application.get("/api/status", dependencies=[Depends(authorize)], tags=["System"])
    def status(request: Request):
        service = request.app.state.knowledge
        documents = service.visible_documents()
        return {
            "mode": settings.rag_mode,
            "access_level": settings.access_level,
            "document_count": len(documents),
            "departments": dict(sorted(Counter(d.metadata.department for d in documents).items())),
        }

    @application.get("/api/documents", dependencies=[Depends(authorize)], tags=["Knowledge"])
    def documents(
        request: Request,
        search: str = Query(default="", max_length=200),
        department: str | None = None,
    ):
        return {"documents": request.app.state.knowledge.list_documents(search, department)}

    @application.get(
        "/api/documents/{document_id}", dependencies=[Depends(authorize)], tags=["Knowledge"]
    )
    def document(request: Request, document_id: str):
        result = request.app.state.knowledge.document(document_id)
        if not result:
            raise HTTPException(
                status_code=404, detail="Document not found or unavailable to your workspace."
            )
        return result

    @application.post(
        "/api/query",
        response_model=QueryResponse,
        dependencies=[Depends(authorize)],
        tags=["Assistant"],
    )
    def query(payload: QueryRequest, request: Request):
        slots = request.app.state.query_slots
        if not slots.acquire(blocking=False):
            raise HTTPException(
                status_code=429, detail="The assistant is busy. Please try again shortly."
            )
        try:
            return request.app.state.knowledge.query(payload.query)
        except Exception:
            logger.exception("RAG query failed")
            raise HTTPException(
                status_code=503,
                detail="The assistant couldn’t complete this request. Please try again.",
            ) from None
        finally:
            slots.release()

    @application.post(
        "/api/documents/upload",
        dependencies=[Depends(authorize)],
        tags=["Knowledge"],
    )
    async def upload_documents(
        request: Request,
        files: list[UploadFile] = File(...),
        department: str = Form(default="Engineering"),
        access_level: str = Form(default="EMPLOYEE"),
    ):
        """Upload knowledge documents and reindex the knowledge base."""
        if department not in DEPARTMENT_FOLDERS:
            raise HTTPException(status_code=422, detail=f"Unknown department: {department}")
        if access_level not in VALID_ACCESS_LEVELS:
            raise HTTPException(status_code=422, detail=f"Invalid access level: {access_level}")

        settings = request.app.state.settings
        target_dir = Path(settings.knowledge_dir) / DEPARTMENT_FOLDERS[department]
        target_dir.mkdir(parents=True, exist_ok=True)

        uploaded, skipped, existing_ids = [], [], set()

        for upload in files:
            filename = upload.filename or "untitled"
            ext = Path(filename).suffix.lower()

            if ext not in UPLOAD_EXTENSIONS:
                skipped.append({"filename": filename, "reason": f"Unsupported type: {ext}. Use .md, .markdown, .txt, .pdf, or .docx."})
                continue

            raw = await upload.read()
            if len(raw) > MAX_FILE_BYTES:
                skipped.append({"filename": filename, "reason": "File exceeds 10 MB limit."})
                continue

            # Binary formats: validate by extracting, then save as-is.
            # The loader will extract text at reindex time.
            if ext in (".pdf", ".docx"):
                from app.ingestion.extractors import extract_pdf_text, extract_docx_text

                try:
                    if ext == ".pdf":
                        extract_pdf_text(raw)
                    else:
                        extract_docx_text(raw)
                except ValueError as exc:
                    skipped.append({"filename": filename, "reason": str(exc)})
                    continue

                safe_name = _slugify(_title_from_filename(filename)) + ext
                save_path = target_dir / safe_name
                if save_path.exists():
                    skipped.append({"filename": filename, "reason": f"A file named '{safe_name}' already exists in {department}."})
                    continue

                save_path.write_bytes(raw)
                uploaded.append({"filename": filename, "saved_as": safe_name})
                continue

            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError:
                skipped.append({"filename": filename, "reason": "File is not valid UTF-8 text."})
                continue

            title = _title_from_filename(filename)

            if content.strip().startswith("---"):
                markdown = content
                fm_match = re.match(r"^---\s*\n(.*?)\n---", content.strip(), re.DOTALL)
                if fm_match:
                    for line in fm_match.group(1).splitlines():
                        if line.strip().startswith("document_id:"):
                            doc_id = line.split(":", 1)[1].strip()
                            if doc_id in existing_ids:
                                skipped.append({"filename": filename, "reason": f"Duplicate document ID: {doc_id}"})
                                markdown = None
                            else:
                                existing_ids.add(doc_id)
                            break
                if markdown is None:
                    continue
            else:
                slug = _slugify(title)
                prefix = DEPARTMENT_PREFIXES.get(department, "doc")
                document_id = f"{prefix}_{slug}_{int(time.time() * 1000) % 1000000}"
                while document_id in existing_ids:
                    document_id += "_"
                existing_ids.add(document_id)
                markdown = _build_markdown(document_id, title, department, access_level, content)

            safe_name = _slugify(title) + ".md"
            save_path = target_dir / safe_name

            if save_path.exists():
                skipped.append({"filename": filename, "reason": f"A file named '{safe_name}' already exists in {department}."})
                continue

            save_path.write_text(markdown, encoding="utf-8")
            uploaded.append({"filename": filename, "saved_as": safe_name})

        if not uploaded:
            reasons = "; ".join(f"{s['filename']}: {s['reason']}" for s in skipped) or "No valid files found."
            raise HTTPException(status_code=422, detail=reasons)

        try:
            request.app.state.knowledge = KnowledgeService(settings)
        except Exception:
            logger.exception("Knowledge base reindex failed after upload")
            raise HTTPException(
                status_code=500,
                detail="Files saved but reindexing failed. The knowledge base will update on the next server restart.",
            ) from None

        return {
            "uploaded": uploaded,
            "skipped": skipped,
            "message": f"{len(uploaded)} file(s) uploaded and indexed successfully.",
        }

    application.mount("/assets", StaticFiles(directory=ROOT / "frontend"), name="assets")

    @application.get("/", include_in_schema=False)
    def index():
        return FileResponse(ROOT / "frontend" / "index.html")

    return application


app = create_app()

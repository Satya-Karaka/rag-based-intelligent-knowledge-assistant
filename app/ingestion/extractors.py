"""Text extraction for PDF and DOCX documents.

Extracted content is converted to Markdown with YAML front matter so it flows
through the existing ingestion pipeline (parser → chunker → retriever) unchanged.
"""

import hashlib
import re
from io import BytesIO
from pathlib import Path

# Folder name → (department label, document-id prefix)
FOLDER_TO_DEPARTMENT = {
    "hr": ("HR", "hr"),
    "engineering": ("Engineering", "eng"),
    "security": ("Security", "sec"),
    "devops": ("DevOps", "dev"),
    "ai_ml": ("AI & ML", "ai"),
}


def _department_from_path(path: Path) -> tuple[str, str]:
    """Return (department_name, id_prefix) inferred from the file's parent directory."""
    for parent in path.parents:
        key = parent.name.lower()
        if key in FOLDER_TO_DEPARTMENT:
            return FOLDER_TO_DEPARTMENT[key]
    return "Engineering", "eng"


def _slugify(text: str) -> str:
    """Convert text to a slug suitable for document IDs and filenames."""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40] or "doc"


def _title_from_filename(path: Path) -> str:
    """Derive a human-readable title from a filename stem."""
    return re.sub(r"[_-]+", " ", path.stem).strip().title() or "Untitled"


def _generate_document_id(path: Path, prefix: str, slug: str) -> str:
    """Generate a stable, deterministic document ID from the file path."""
    path_hash = hashlib.md5(str(path).encode()).hexdigest()[:8]
    return f"{prefix}_{slug}_{path_hash}"


def _build_markdown(document_id, title, department, body):
    """Wrap extracted text in Markdown with YAML front matter."""
    return (
        f"---\n"
        f"document_id: {document_id}\n"
        f"title: {title}\n"
        f"department: {department}\n"
        f"section: {title}\n"
        f"document_type: guide\n"
        f"version: 1.0\n"
        f"access_level: EMPLOYEE\n"
        f"---\n\n"
        f"# {title}\n\n{body}\n"
    )


# ---------------------------------------------------------------------------
# PDF extraction
# ---------------------------------------------------------------------------

def extract_pdf_text(raw: bytes) -> str:
    """Extract text from PDF bytes and return a Markdown body.

    Raises ValueError for corrupted, empty, or image-only PDFs.
    """
    from pypdf import PdfReader

    try:
        reader = PdfReader(BytesIO(raw))
    except Exception:
        raise ValueError(
            "Could not read PDF file. The file may be corrupted or password-protected."
        )

    if len(reader.pages) == 0:
        raise ValueError("PDF file has no pages.")

    pages = []
    for i, page in enumerate(reader.pages):
        try:
            text = page.extract_text()
        except Exception:
            continue
        if text and text.strip():
            # Collapse excessive whitespace while preserving paragraph breaks
            cleaned = re.sub(r"\n{3,}", "\n\n", text.strip())
            pages.append(f"## Page {i + 1}\n\n{cleaned}")

    if not pages:
        raise ValueError(
            "No extractable text found in PDF. The file may be image-only or scanned."
        )

    return "\n\n".join(pages)


def extract_pdf(path: Path) -> str:
    """Extract text from a PDF file and return Markdown with front matter."""
    raw = path.read_bytes()
    body = extract_pdf_text(raw)
    department, prefix = _department_from_path(path)
    title = _title_from_filename(path)
    slug = _slugify(title)
    doc_id = _generate_document_id(path, prefix, slug)
    return _build_markdown(doc_id, title, department, body)


# ---------------------------------------------------------------------------
# DOCX extraction
# ---------------------------------------------------------------------------

def extract_docx_text(raw: bytes) -> str:
    """Extract text from DOCX bytes and return a Markdown body.

    Preserves paragraph order, heading structure, and table content.
    Raises ValueError for corrupted or empty documents.
    """
    from docx import Document

    try:
        doc = Document(BytesIO(raw))
    except Exception:
        raise ValueError(
            "Could not read DOCX file. The file may be corrupted or not a valid Word document."
        )

    lines = []

    # Extract paragraphs with heading detection
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = (para.style.name or "").lower() if para.style else ""
        if "heading 1" in style_name or "title" in style_name:
            lines.append(f"## {text}")
        elif "heading 2" in style_name:
            lines.append(f"## {text}")
        elif "heading 3" in style_name:
            lines.append(f"### {text}")
        else:
            lines.append(text)

    # Extract table content as Markdown rows
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):
                lines.append("| " + " | ".join(cells) + " |")

    if not lines:
        raise ValueError("No extractable text found in DOCX file.")

    return "\n\n".join(lines)


def extract_docx(path: Path) -> str:
    """Extract text from a DOCX file and return Markdown with front matter."""
    raw = path.read_bytes()
    body = extract_docx_text(raw)
    department, prefix = _department_from_path(path)
    title = _title_from_filename(path)
    slug = _slugify(title)
    doc_id = _generate_document_id(path, prefix, slug)
    return _build_markdown(doc_id, title, department, body)


# ---------------------------------------------------------------------------
# Unified loader for non-Markdown files
# ---------------------------------------------------------------------------

def load_as_markdown(path: Path) -> str:
    """Load a .txt, .pdf, or .docx file and return Markdown with front matter.

    This is the single entry point used by the loader for any file that is not
    already Markdown. The returned string flows directly into the existing
    parse_document() pipeline.
    """
    ext = path.suffix.lower()
    if ext == ".txt":
        content = path.read_text(encoding="utf-8")
        department, prefix = _department_from_path(path)
        title = _title_from_filename(path)
        slug = _slugify(title)
        doc_id = _generate_document_id(path, prefix, slug)
        return _build_markdown(doc_id, title, department, content)
    elif ext == ".pdf":
        return extract_pdf(path)
    elif ext == ".docx":
        return extract_docx(path)
    raise ValueError(f"Unsupported file type for extraction: {ext}")

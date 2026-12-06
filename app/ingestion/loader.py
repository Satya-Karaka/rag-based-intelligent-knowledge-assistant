from pathlib import Path
from typing import List


SUPPORTED_EXTENSIONS = {".md", ".markdown", ".txt", ".pdf", ".docx"}


def discover_documents(root_dir: str) -> List[Path]:
    """
    Find all supported knowledge-base documents recursively.
    """
    root = Path(root_dir)

    if not root.exists():
        raise FileNotFoundError(
            f"Knowledge base directory does not exist: {root}"
        )

    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def load_document(path: Path) -> str:
    """
    Load a knowledge-base document and return it as Markdown text.

    For .md and .markdown files the raw file content is returned as-is
    (it already contains YAML front matter). For .txt, .pdf, and .docx
    files the content is extracted and wrapped in Markdown with generated
    front matter so it flows through the existing parse_document() pipeline.
    """
    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    ext = path.suffix.lower()
    if ext in (".md", ".markdown"):
        return path.read_text(encoding="utf-8")

    from app.ingestion.extractors import load_as_markdown
    return load_as_markdown(path)
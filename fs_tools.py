"""
File system tools for the resume assistant (Part A).

Every tool catches its own errors and returns plain dicts/lists, so the LLM
always gets a readable result back instead of a Python traceback.
"""

import re
from datetime import datetime
from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".docx"}


def _error(message, **extra):
    return {"success": False, "error": message, **extra}


def _extract_text(path):
    """Return (text, extra_metadata) for a .txt, .pdf or .docx file."""
    ext = path.suffix.lower()

    if ext == ".txt":
        return path.read_text(encoding="utf-8", errors="replace"), {}

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages), {"pages": len(reader.pages)}

    if ext == ".docx":
        from docx import Document

        doc = Document(str(path))
        lines = [p.text for p in doc.paragraphs]
        # resumes sometimes put skills or dates in tables
        for table in doc.tables:
            for row in table.rows:
                lines.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(lines), {}

    raise ValueError(
        f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
    )


def read_file(filepath: str) -> dict:
    """Read a PDF, TXT or DOCX file and return its text plus metadata."""
    try:
        path = Path(filepath)
        if not path.is_file():
            return _error(f"File not found: {filepath}")

        text, extra = _extract_text(path)
        stat = path.stat()
        metadata = {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "size_bytes": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
            "word_count": len(text.split()),
            **extra,
        }
        return {"success": True, "filepath": str(path), "content": text, "metadata": metadata}
    except Exception as e:
        return _error(f"Could not read {filepath}: {e}")


def list_files(directory: str, extension: str = None) -> list:
    """
    List files in a directory (not recursive), optionally filtered by extension.

    Returns a list of {name, size_bytes, modified} dicts. If something goes
    wrong the list holds a single {"error": ...} dict instead.
    """
    try:
        folder = Path(directory)
        if not folder.is_dir():
            return [{"error": f"Directory not found: {directory}"}]

        if extension:
            extension = extension.lower()
            if not extension.startswith("."):
                extension = "." + extension

        results = []
        for item in sorted(folder.iterdir()):
            if not item.is_file():
                continue
            if extension and item.suffix.lower() != extension:
                continue
            stat = item.stat()
            results.append(
                {
                    "name": item.name,
                    "size_bytes": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
                }
            )
        return results
    except Exception as e:
        return [{"error": f"Could not list {directory}: {e}"}]


def write_file(filepath: str, content: str) -> dict:
    """Write text to a file, creating parent directories if needed."""
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {
            "success": True,
            "filepath": str(path),
            "bytes_written": len(content.encode("utf-8")),
        }
    except Exception as e:
        return _error(f"Could not write {filepath}: {e}")


def search_in_file(filepath: str, keyword: str, context_chars: int = 60, max_matches: int = 20) -> dict:
    """
    Case-insensitive keyword search. Each match comes with the surrounding
    text and the line number it was found on.
    """
    try:
        if not keyword or not keyword.strip():
            return _error("Keyword must not be empty")

        result = read_file(filepath)
        if not result["success"]:
            return result

        text = result["content"]
        matches = []
        total = 0
        for m in re.finditer(re.escape(keyword), text, re.IGNORECASE):
            total += 1
            if len(matches) >= max_matches:
                continue
            start = max(0, m.start() - context_chars)
            end = min(len(text), m.end() + context_chars)
            snippet = " ".join(text[start:end].split())  # collapse newlines/spaces
            matches.append(
                {
                    "line": text.count("\n", 0, m.start()) + 1,
                    "matched_text": m.group(0),
                    "context": snippet,
                }
            )

        return {
            "success": True,
            "filepath": filepath,
            "keyword": keyword,
            "total_matches": total,
            "matches": matches,
        }
    except Exception as e:
        return _error(f"Could not search {filepath}: {e}")

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[3]
LITERATURE_ROOT = PROJECT_ROOT / "01_Literature"
PDF_ROOT = LITERATURE_ROOT / "source_PDFs"


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative_posix(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def safe_stem(path: Path) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", path.stem).strip("._")
    return value[:80] or "document"


def text_classification(page_char_counts: list[int]) -> str:
    if not page_char_counts:
        return "empty_or_unreadable"
    if all(count <= 10 for count in page_char_counts):
        return "likely_scanned"
    sparse_ratio = sum(count < 40 for count in page_char_counts) / len(page_char_counts)
    if sparse_ratio >= 0.80:
        return "likely_scanned"
    if sparse_ratio >= 0.20:
        return "mixed_or_sparse"
    return "text_based"


def find_dois(text: str) -> list[str]:
    pattern = re.compile(r"\b10\.\d{4,9}/[-._;()/:%\w]+", re.IGNORECASE)
    values = {item.rstrip(".,;:)]}>").lower() for item in pattern.findall(text)}
    return sorted(value for value in values if len(value) > 7)


def open_pdf(path: Path) -> pymupdf.Document:
    return pymupdf.open(str(path))

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class UnsupportedDocumentError(ValueError):
    pass


SUPPORTED_SUFFIXES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


@dataclass(frozen=True)
class DocumentPayload:
    filename: str
    mime_type: str
    data: bytes


def _detect_mime_type(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    try:
        return SUPPORTED_SUFFIXES[suffix]
    except KeyError as exc:
        raise UnsupportedDocumentError(
            f"Unsupported file type '{suffix}'. Supported types: {', '.join(sorted(SUPPORTED_SUFFIXES))}."
        ) from exc


def load_document(file_path: str | Path) -> DocumentPayload:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    data = path.read_bytes()
    return build_document_payload(path.name, data)


def build_document_payload(filename: str, data: bytes) -> DocumentPayload:
    if not data:
        raise ValueError("Document is empty.")

    mime_type = _detect_mime_type(filename)
    return DocumentPayload(filename=filename, mime_type=mime_type, data=data)

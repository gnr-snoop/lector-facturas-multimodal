from __future__ import annotations

from pathlib import Path
from typing import Protocol

from invoice_extractor.config import Settings
from invoice_extractor.document import build_document_payload, load_document
from invoice_extractor.gemini import GeminiInvoiceExtractor
from invoice_extractor.models import InvoiceExtraction
from invoice_extractor.normalization import normalize_invoice_extraction


class InvoiceExtractor(Protocol):
    def extract(self, document: object) -> InvoiceExtraction: ...


class InvoiceExtractionService:
    def __init__(self, extractor: InvoiceExtractor) -> None:
        self._extractor = extractor

    def extract_file(self, file_path: str | Path) -> InvoiceExtraction:
        payload = load_document(file_path)
        return normalize_invoice_extraction(self._extractor.extract(payload))

    def extract_bytes(self, filename: str, data: bytes) -> InvoiceExtraction:
        payload = build_document_payload(filename, data)
        return normalize_invoice_extraction(self._extractor.extract(payload))


def build_default_service() -> InvoiceExtractionService:
    settings = Settings.from_env()
    return InvoiceExtractionService(GeminiInvoiceExtractor(settings=settings))

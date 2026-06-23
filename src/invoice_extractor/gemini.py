from __future__ import annotations

from google import genai
from google.genai import types

from invoice_extractor.config import Settings
from invoice_extractor.document import DocumentPayload
from invoice_extractor.models import InvoiceExtraction
from invoice_extractor.prompt import SYSTEM_INSTRUCTION, build_extraction_prompt
from invoice_extractor.schema_loader import load_gemini_invoice_schema


class ExtractionError(RuntimeError):
    pass


class GeminiInvoiceExtractor:
    def __init__(self, settings: Settings, client: genai.Client | None = None) -> None:
        self._settings = settings
        self._schema = load_gemini_invoice_schema()
        self._client = client or genai.Client(api_key=settings.gemini_api_key)

    def extract(self, document: DocumentPayload) -> InvoiceExtraction:
        response = self._client.models.generate_content(
            model=self._settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=document.data, mime_type=document.mime_type),
                build_extraction_prompt(document.filename),
            ],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=self._schema,
            ),
        )

        response_text = getattr(response, "text", "")
        if not response_text:
            raise ExtractionError("Gemini returned an empty response.")

        try:
            return InvoiceExtraction.model_validate_json(response_text)
        except Exception as exc:  # pragma: no cover - defensive boundary
            raise ExtractionError("Gemini response did not match the invoice schema.") from exc

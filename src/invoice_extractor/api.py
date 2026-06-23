from __future__ import annotations

from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from invoice_extractor.config import Settings
from invoice_extractor.document import SUPPORTED_SUFFIXES
from invoice_extractor.models import InvoiceExtraction
from invoice_extractor.service import InvoiceExtractionService, build_default_service

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_INPUT_DIR = _PROJECT_ROOT / "input"
_OUTPUT_DIR = _PROJECT_ROOT / "output"


def _list_invoices() -> list[dict[str, str]]:
    invoices = []
    for path in sorted(_INPUT_DIR.iterdir()):
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        output_name = path.stem + ".json"
        output_path = _OUTPUT_DIR / output_name
        invoices.append({
            "id": path.stem,
            "input_filename": path.name,
            "output_filename": output_name,
            "file_type": path.suffix.lower().lstrip("."),
            "has_output": output_path.is_file(),
        })
    return invoices


def create_app(service: InvoiceExtractionService | None = None) -> FastAPI:
    app = FastAPI(title="Invoice AI Extractor", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def get_service() -> InvoiceExtractionService:
        return service or build_default_service()

    @app.get("/health")
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/invoices")
    def list_invoices() -> list[dict[str, str | bool]]:
        return _list_invoices()

    @app.get("/invoices/{invoice_id}")
    def get_invoice_output(invoice_id: str) -> JSONResponse:
        output_path = _OUTPUT_DIR / f"{invoice_id}.json"
        if not output_path.is_file():
            return JSONResponse(status_code=404, content={"error": "Invoice output not found"})
        import json
        return JSONResponse(content=json.loads(output_path.read_text(encoding="utf-8")))

    @app.post("/extract", response_model=InvoiceExtraction)
    async def extract_invoice(
        file: Annotated[UploadFile, File(...)],
        extraction_service: InvoiceExtractionService = Depends(get_service),
    ) -> InvoiceExtraction:
        content = await file.read()
        return extraction_service.extract_bytes(file.filename or "upload.pdf", content)

    if _INPUT_DIR.is_dir():
        app.mount("/input", StaticFiles(directory=str(_INPUT_DIR)), name="input")
    if _OUTPUT_DIR.is_dir():
        app.mount("/output", StaticFiles(directory=str(_OUTPUT_DIR)), name="output")

    return app


def run() -> None:
    settings = Settings.from_env()
    uvicorn.run(create_app(), host=settings.api_host, port=settings.api_port)

from fastapi.testclient import TestClient

from invoice_extractor.api import create_app
from invoice_extractor.models import InvoiceExtraction, InvoiceItem
from invoice_extractor.service import InvoiceExtractionService


class StubExtractor:
    def extract(self, document: object) -> InvoiceExtraction:
        return InvoiceExtraction(
            company_name="Proveedor API",
            cuil="20123456783",
            items=[InvoiceItem(description="Hosting", quantity=1, unit_price=25.0, line_total=25.0)],
            total_amount=25.0,
            currency="usd",
            emission_date="17-06-2026",
            invoice_type="International",
        )


def test_extract_endpoint_returns_valid_json() -> None:
    app = create_app(service=InvoiceExtractionService(extractor=StubExtractor()))
    client = TestClient(app)

    response = client.post(
        "/extract",
        files={"file": ("invoice.jpg", b"image-bytes", "image/jpeg")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["company_name"] == "Proveedor API"
    assert body["currency"] == "USD"
    assert body["emission_date"] == "2026-06-17"

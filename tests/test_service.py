from invoice_extractor.models import InvoiceExtraction, InvoiceItem
from invoice_extractor.service import InvoiceExtractionService


class StubExtractor:
    def extract(self, document: object) -> InvoiceExtraction:
        return InvoiceExtraction(
            company_name="Proveedor Demo",
            cuil="20123456783",
            items=[
                InvoiceItem(
                    description="Consultoria",
                    quantity=2,
                    unit_price=1500.0,
                    line_total=3000.0,
                )
            ],
            total_amount=3000.0,
            currency="ars",
            emission_date="2026-06-17",
            invoice_type="B",
        )


def test_extract_bytes_normalizes_output() -> None:
    service = InvoiceExtractionService(extractor=StubExtractor())

    result = service.extract_bytes("invoice.jpg", b"fake image bytes")

    assert result.cuil == "20-12345678-3"
    assert result.currency == "ARS"
    assert result.invoice_type == "B"

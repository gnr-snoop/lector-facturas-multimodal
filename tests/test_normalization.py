from invoice_extractor.models import InvoiceExtraction, InvoiceItem
from invoice_extractor.normalization import normalize_cuil, normalize_invoice_extraction


def test_normalize_cuil_formats_plain_digits() -> None:
    assert normalize_cuil("20123456783") == "20-12345678-3"


def test_normalize_invoice_extraction_maps_fields() -> None:
    extraction = InvoiceExtraction(
        company_name=" ACME SA ",
        cuil="20 12345678 3",
        items=[InvoiceItem(description=" Service ", quantity=1, unit_price=100.0, line_total=100.0)],
        total_amount=100.0,
        currency="us$",
        emission_date="17/06/2026",
        invoice_type="factura a",
    )

    normalized = normalize_invoice_extraction(extraction)

    assert normalized.company_name == "ACME SA"
    assert normalized.cuil == "20-12345678-3"
    assert normalized.items[0].description == "Service"
    assert normalized.currency == "USD"
    assert normalized.emission_date == "2026-06-17"
    assert normalized.invoice_type == "A"

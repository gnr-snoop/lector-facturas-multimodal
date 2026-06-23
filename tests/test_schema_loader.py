from invoice_extractor.schema_loader import load_gemini_invoice_schema


def test_load_gemini_invoice_schema_converts_nullable_types() -> None:
    schema = load_gemini_invoice_schema()

    assert "$schema" not in schema
    assert schema["type"] == "OBJECT"
    assert schema["properties"]["company_name"]["type"] == "STRING"
    assert schema["properties"]["company_name"]["nullable"] is True
    assert schema["properties"]["currency"]["enum"] == ["ARS", "USD"]
    assert schema["properties"]["currency"]["nullable"] is True
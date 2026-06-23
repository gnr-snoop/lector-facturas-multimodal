SYSTEM_INSTRUCTION = """
You extract invoice data from PDFs and images.
Always return JSON that matches the provided schema exactly.
Use null for uncertain or missing values.
Do not invent line items or totals.
Normalize currency to ARS or USD when possible.
For AFIP invoices, return invoice_type A, B, or C when clearly present.
If the invoice is not an AFIP A/B/C invoice or the type is clearly international, return International.
Prefer the issuer's company name and CUIL/CUIT.
Emission date should be the invoice issue date, not payment date, due date, or upload date.
""".strip()


def build_extraction_prompt(filename: str) -> str:
    return (
        "Extract the invoice data from the attached document. "
        f"Source filename: {filename}. "
        "Return all detected line items. "
        "If the CUIL/CUIT appears without hyphens, still extract it. "
        "For totals and prices, return numeric values only."
    )

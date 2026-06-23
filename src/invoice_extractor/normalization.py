from __future__ import annotations

import re
from datetime import datetime

from invoice_extractor.models import InvoiceExtraction, InvoiceItem


def normalize_cuil(value: str | None) -> str | None:
    if not value:
        return None

    digits = re.sub(r"\D", "", value)
    if len(digits) == 11:
        return f"{digits[:2]}-{digits[2:10]}-{digits[10]}"
    if len(digits) == 10:
        return f"{digits[:2]}-{digits[2:9]}-{digits[9]}"
    if re.fullmatch(r"\d{2}-\d{7,8}-\d", value):
        return value
    return None


def normalize_currency(value: str | None) -> str | None:
    if not value:
        return None

    cleaned = value.strip().upper()
    currency_map = {
        "ARS": "ARS",
        "$": "ARS",
        "PESOS": "ARS",
        "PESO": "ARS",
        "PESOS ARGENTINOS": "ARS",
        "USD": "USD",
        "US$": "USD",
        "U$S": "USD",
        "DOLAR": "USD",
        "DOLARES": "USD",
        "DOLLAR": "USD",
        "DOLLARS": "USD",
    }
    return currency_map.get(cleaned)


def normalize_invoice_type(value: str | None) -> str:
    if not value:
        return "International"

    cleaned = value.strip().upper()
    if cleaned in {"A", "B", "C"}:
        return cleaned
    for invoice_type in ("A", "B", "C"):
        if f"FACTURA {invoice_type}" in cleaned or f"TIPO {invoice_type}" in cleaned:
            return invoice_type
    return "International"


def normalize_date(value: str | None) -> str | None:
    if not value:
        return None

    candidate = value.strip()
    formats = (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%Y/%m/%d",
    )
    for fmt in formats:
        try:
            return datetime.strptime(candidate, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def normalize_invoice_extraction(extraction: InvoiceExtraction) -> InvoiceExtraction:
    normalized_items = [
        InvoiceItem(
            description=item.description.strip() if item.description else None,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.line_total,
        )
        for item in extraction.items
    ]

    return InvoiceExtraction(
        company_name=extraction.company_name.strip() if extraction.company_name else None,
        cuil=normalize_cuil(extraction.cuil),
        items=normalized_items,
        total_amount=extraction.total_amount,
        currency=normalize_currency(extraction.currency),
        emission_date=normalize_date(extraction.emission_date),
        invoice_type=normalize_invoice_type(extraction.invoice_type),
    )

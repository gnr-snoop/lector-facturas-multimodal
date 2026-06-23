from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class InvoiceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str | None = Field(
        default=None,
        description="Product or service description for the line item.",
    )
    quantity: float | None = Field(
        default=None,
        description="Billed quantity for the line item.",
    )
    unit_price: float | None = Field(
        default=None,
        description="Price per unit for the line item.",
    )
    line_total: float | None = Field(
        default=None,
        description="Total amount for the line item.",
    )


class InvoiceExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_name: str | None = Field(
        default=None,
        description="Vendor or issuer company name shown on the invoice.",
    )
    cuil: str | None = Field(
        default=None,
        description="Issuer CUIL/CUIT. Raw model output may be unformatted before normalization.",
    )
    items: list[InvoiceItem] = Field(
        default_factory=list,
        description="All identified invoice line items.",
    )
    total_amount: float | None = Field(
        default=None,
        description="Grand total of the invoice.",
    )
    currency: str | None = Field(
        default=None,
        description="Currency value from the document or model output before normalization.",
    )
    emission_date: str | None = Field(
        default=None,
        description="Invoice issue date before normalization to YYYY-MM-DD.",
    )
    invoice_type: str = Field(
        description="AFIP invoice letter or descriptive raw value before normalization.",
    )

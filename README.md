# Invoice AI Extractor

Python project for invoice data extraction using Gemini structured output.

## Supported inputs

- Text PDFs
- Scanned PDFs
- JPG and JPEG images

## Extracted fields

- `company_name`
- `cuil`
- `items[]` with `description`, `quantity`, `unit_price`, `line_total`
- `total_amount`
- `currency` as `ARS` or `USD`
- `emission_date`
- `invoice_type` as `A`, `B`, `C`, or `International`

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .[dev]
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `.env`.

## CLI

```powershell
invoice-extract .\input\some-invoice.pdf
invoice-extract .\input\some-invoice.jpg --output .\result.json
```

## Batch CLI Runner

```powershell
.\.venv\Scripts\python.exe .\scripts\batch_extract.py
```

This runs the CLI once per supported file in the `input` folder and writes one JSON file per invoice into the `output` folder.

```powershell
.\.venv\Scripts\python.exe .\scripts\batch_extract.py --recursive
```

## API

```powershell
invoice-api
```

Then send a multipart file to `POST /extract`.

## Notes

- The project sends the document directly to Gemini vision.
- The model is constrained by [schema/invoice.schema.json](schema/invoice.schema.json).
- Unknown values should come back as `null`, not fabricated guesses.

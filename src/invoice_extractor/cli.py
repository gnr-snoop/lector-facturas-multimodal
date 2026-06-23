from __future__ import annotations

import argparse
from pathlib import Path

from invoice_extractor.config import ConfigurationError
from invoice_extractor.gemini import ExtractionError
from invoice_extractor.service import build_default_service


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract invoice data from a PDF or JPG using Gemini.")
    parser.add_argument("input_path", help="Path to a PDF, JPG, or JPEG invoice file.")
    parser.add_argument("-o", "--output", help="Optional output path for the extracted JSON.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        service = build_default_service()
        result = service.extract_file(args.input_path)
    except (ConfigurationError, ExtractionError, FileNotFoundError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

    rendered = result.model_dump_json(indent=2)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()

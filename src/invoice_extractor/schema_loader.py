from __future__ import annotations

import json
from pathlib import Path
from typing import Any


TYPE_NAME_MAP = {
    "string": "STRING",
    "number": "NUMBER",
    "integer": "INTEGER",
    "boolean": "BOOLEAN",
    "array": "ARRAY",
    "object": "OBJECT",
    "null": "NULL",
}


def get_invoice_schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "schema" / "invoice.schema.json"


def load_invoice_schema() -> dict[str, Any]:
    return json.loads(get_invoice_schema_path().read_text(encoding="utf-8"))


def load_gemini_invoice_schema() -> dict[str, Any]:
    return _convert_to_gemini_schema(load_invoice_schema())


def _convert_to_gemini_schema(schema: Any) -> Any:
    if isinstance(schema, list):
        return [_convert_to_gemini_schema(item) for item in schema]

    if not isinstance(schema, dict):
        return schema

    converted: dict[str, Any] = {}
    nullable = False

    for key, value in schema.items():
        if key == "$schema":
            continue

        if key == "additionalProperties":
            continue

        if key == "type" and isinstance(value, list):
            non_null_types = [item for item in value if item != "null"]
            nullable = "null" in value
            if len(non_null_types) != 1:
                raise ValueError(f"Unsupported union type in schema: {value}")
            converted[key] = TYPE_NAME_MAP[non_null_types[0]]
            continue

        if key == "type" and isinstance(value, str):
            converted[key] = TYPE_NAME_MAP.get(value, value)
            continue

        if key == "enum" and isinstance(value, list):
            non_null_values = [item for item in value if item is not None]
            if len(non_null_values) != len(value):
                nullable = True
            converted[key] = non_null_values
            continue

        converted[key] = _convert_to_gemini_schema(value)

    if nullable:
        converted["nullable"] = True

    return converted

"""Validate local JSON and CSV data against a ValidPyKit schema."""
import csv
from ._json import loads
from pathlib import Path
from .schema import Schema, ListSchema, Result, Field

def validate_json_file(path: str | Path, schema: Schema | ListSchema) -> Result:
    """Read UTF-8 JSON and validate it. File access failures propagate."""
    try:
        with open(path, encoding="utf-8") as stream:
            data = loads(stream.read())
    except (ValueError, RecursionError):
        return Result({"$": ["Invalid JSON"]})
    return schema.validate(data)

def validate_csv_file(path: str | Path, schema: Schema) -> Result:
    """Validate header-based CSV rows (all cell values are strings)."""
    errors: dict[str, list[str]] = {}
    try:
        with open(path, encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames) or any(not h for h in rows.fieldnames):
                return Result({"$": ["Invalid CSV header"]})
            missing = [key for key, field in schema.fields.items()
                       if key not in rows.fieldnames and not (isinstance(field, Field) and field.optional)]
            if missing:
                errors["$"] = ["Missing schema columns"]
            if not schema.allow_extra and any(key not in schema.fields for key in rows.fieldnames):
                errors.setdefault("$", []).append("Unexpected CSV columns")
            if errors:
                return Result(errors)
            for i, row in enumerate(rows, 1):
                root = f"row[{i}]"
                if None in row or any(v is None for v in row.values()):
                    errors[root] = ["Incorrect column count"]
                    continue
                for key, messages in schema.validate(row).errors.items():
                    errors[root if key == "$" else f"{root}.{key}"] = messages
    except (csv.Error, UnicodeError):
        errors["$"] = ["Invalid CSV"]
    return Result(errors)

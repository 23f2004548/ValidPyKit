"""Internal shared JSON parser."""
import json
from typing import Any

def _reject_constant(token: str) -> None:
    raise ValueError("Nonstandard JSON constant")

def loads(value: str | bytes) -> Any:
    """Reject the nonstandard NaN/Infinity constants in Python's JSON parser."""
    return json.loads(value, parse_constant=_reject_constant)

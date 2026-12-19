"""Composable validation of scalars, nested objects and arrays."""
from __future__ import annotations
from collections.abc import Mapping, Iterable
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Rule:
    check: Callable[[object], bool]
    message: str

@dataclass
class Result:
    errors: dict[str, list[str]]

    @property
    def valid(self) -> bool:
        return not self.errors

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValidationError(self.errors)

class ValidationError(ValueError):
    def __init__(self, errors: Mapping[str, list[str]]) -> None:
        self.errors = {key: list(messages) for key, messages in errors.items()}
        super().__init__("Validation failed")

@dataclass(frozen=True)
class Field:
    """Explicit policies for missing and null values (independently)."""
    rules: Iterable[Rule] | Schema | ListSchema
    optional: bool = False
    nullable: bool = False

@dataclass(frozen=True)
class CrossRule:
    check: Callable[[Mapping[str, object]], bool]
    message: str

def _compile(spec):
    if isinstance(spec, Field):
        return Field(_compile(spec.rules), spec.optional, spec.nullable)
    if isinstance(spec, (Schema, ListSchema)):
        return spec
    return tuple(spec)

def _check(spec, value, present=True):
    if isinstance(spec, Field):
        if not present:
            return {} if spec.optional else {"$": ["Field is required"]}
        if value is None:
            return {} if spec.nullable else {"$": ["Null is not allowed"]}
        return _check(spec.rules, value)
    if isinstance(spec, (Schema, ListSchema)):
        return spec.validate(value).errors
    messages = [rule.message for rule in spec if not rule.check(value)]
    return {"$": messages} if messages else {}

def _prefix(errors, name):
    return {name if path == "$" else name + ("" if path.startswith("[") else ".") + path: msgs
            for path, msgs in errors.items()}

class Schema:
    def __init__(self, fields: Mapping[str, Iterable[Rule] | Schema | ListSchema | Field],
                 *, cross_rules: Iterable[CrossRule] = (), allow_extra: bool = True) -> None:
        if any(not isinstance(name, str) or not name or any(c in name for c in ".[]") or name == "$" for name in fields):
            raise ValueError("Field names must be nonempty strings without dots/brackets and cannot be '$'")
        self.fields = {name: _compile(spec) for name, spec in fields.items()}
        self.cross_rules = tuple(cross_rules)
        self.allow_extra = allow_extra

    def validate(self, data: object) -> Result:
        if not isinstance(data, Mapping):
            return Result({"$": ["Expected an object"]})
        errors: dict[str, list[str]] = {}
        for name, spec in self.fields.items():
            errors.update(_prefix(_check(spec, data.get(name), name in data), name))
        if not self.allow_extra and any(key not in self.fields for key in data):
            errors.setdefault("$", []).append("Unexpected fields")
        # Cross checks run only after successful field checks.
        if not errors:
            for rule in self.cross_rules:
                if not rule.check(data):
                    errors.setdefault("$", []).append(rule.message)
        return Result(errors)

class ListSchema:
    """Validate each item of a list, with optional length bounds."""
    def __init__(self, items: Iterable[Rule] | Schema | ListSchema | Field,
                 *, minimum: int = 0, maximum: int | None = None) -> None:
        if minimum < 0 or (maximum is not None and maximum < minimum):
            raise ValueError("Invalid list bounds")
        self.items = _compile(items)
        self.minimum = minimum
        self.maximum = maximum

    def validate(self, data: object) -> Result:
        if not isinstance(data, list):
            return Result({"$": ["Expected an array"]})
        errors: dict[str, list[str]] = {}
        if len(data) < self.minimum or (self.maximum is not None and len(data) > self.maximum):
            errors["$"] = ["Invalid array length"]
        for i, value in enumerate(data):
            errors.update(_prefix(_check(self.items, value), f"[{i}]"))
        return Result(errors)

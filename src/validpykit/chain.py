"""Fluent, reusable validation of an individual value."""
from __future__ import annotations
from typing import Callable
from . import validate as v
from .schema import Rule, Result

class Validator:
    """Build a chain of checks. Checks run only when validate() is called."""

    def __init__(self, value: object) -> None:
        self._value = value
        self._rules: list[Rule] = []

    def custom(self, check: Callable[[object], bool], message: str) -> Validator:
        self._rules.append(Rule(check, message))
        return self

    def required(self, message: str = "Value is required") -> Validator:
        return self.custom(v.required, message)

    def email(self, message: str = "Invalid email format") -> Validator:
        return self.custom(v.email, message)

    def phone(self, message: str = "Invalid phone format") -> Validator:
        return self.custom(v.phone, message)

    def url(self, message: str = "Invalid URL format") -> Validator:
        return self.custom(v.url, message)

    def username(self, message: str = "Invalid username") -> Validator:
        return self.custom(v.username, message)

    def min_length(self, minimum: int, message: str | None = None) -> Validator:
        if minimum < 0:
            raise ValueError("minimum must be nonnegative")
        return self.custom(lambda value: v.length(value, minimum),
                           message if message is not None else f"Minimum length is {minimum}")

    def max_length(self, maximum: int, message: str | None = None) -> Validator:
        if maximum < 0:
            raise ValueError("maximum must be nonnegative")
        return self.custom(lambda value: v.length(value, maximum=maximum),
                           message if message is not None else f"Maximum length is {maximum}")

    def number_range(self, minimum: int | float, maximum: int | float,
                     message: str | None = None) -> Validator:
        if minimum > maximum:
            raise ValueError("minimum must not exceed maximum")
        return self.custom(lambda value: v.number_range(value, minimum, maximum),
                           message if message is not None else f"Expected a number between {minimum} and {maximum}")

    def type_is(self, expected: type, message: str | None = None) -> Validator:
        """Require the exact type, distinguishing int and bool."""
        if not isinstance(expected, type):
            raise TypeError("expected must be a type")
        return self.custom(lambda value: type(value) is expected,
                           message if message is not None else f"Expected {expected.__name__}")

    def regex(self, pattern: str, message: str = "Invalid format") -> Validator:
        return self.custom(lambda value: v.regex(value, pattern), message)

    def validate(self) -> Result:
        messages = [rule.message for rule in self._rules if not rule.check(self._value)]
        return Result({"value": messages} if messages else {})

"""Lightweight format validators returning booleans."""
import re
import ipaddress
import math
from decimal import Decimal, InvalidOperation
from datetime import datetime
from urllib.parse import urlsplit
from typing import Callable


def email(value: object) -> bool:
    """Check common ASCII email syntax, not mailbox existence."""
    if not isinstance(value, str) or len(value) > 254:
        return False
    local, sep, domain = value.rpartition('@')
    return bool(sep and len(local) <= 64 and re.fullmatch(r"[A-Za-z0-9_+!#$%&'*=/^`{|}~-]+(?:\.[A-Za-z0-9_+!#$%&'*=/^`{|}~-]+)*", local) and _domain(domain))


def _domain(value: str) -> bool:
    return len(value) <= 253 and '.' in value and all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', part) for part in value.split('.')) and value.split('.')[-1].isalpha()


def phone(value: object) -> bool:
    """Check an optional plus sign followed by 7–15 ASCII digits."""
    return isinstance(value, str) and bool(re.fullmatch(r'\+?[0-9]{7,15}', value))


def url(value: object) -> bool:
    """Check common HTTP(S) URL syntax, not reachability."""
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in value):
        return False
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        port = parsed.port  # Access validates the port syntax and range.
        if parsed.netloc.endswith(':'):
            return False
        return bool(parsed.scheme in ('http', 'https') and host and (host == 'localhost' or _domain(host) or ipv4(host) or ipv6(host)))
    except ValueError:
        return False


def password(value: object, min_length: int = 8) -> bool:
    """Check length, upper/lowercase, digit and symbol requirements."""
    return isinstance(value, str) and len(value) >= min_length and all((any(c.isupper() for c in value), any(c.islower() for c in value), any(c.isdigit() for c in value), any(not c.isalnum() and not c.isspace() for c in value)))


def ipv4(value: object) -> bool:
    try:
        return isinstance(value, str) and isinstance(ipaddress.ip_address(value), ipaddress.IPv4Address)
    except ValueError:
        return False


def ipv6(value: object) -> bool:
    try:
        return isinstance(value, str) and isinstance(ipaddress.ip_address(value), ipaddress.IPv6Address)
    except ValueError:
        return False


def integer(value: object) -> bool:
    return type(value) is int or (isinstance(value, str) and bool(re.fullmatch(r'[+-]?[0-9]+', value)))


def numeric(value: object) -> bool:
    if type(value) is int:
        return True
    if not isinstance(value, (float, str)):
        return False
    try:
        return math.isfinite(float(value))
    except (ValueError, OverflowError):
        return False


def alphabetic(value: object) -> bool:
    return isinstance(value, str) and value.isalpha()


def alphanumeric(value: object) -> bool:
    return isinstance(value, str) and value.isalnum()


def empty(value: object) -> bool:
    return value is None or (isinstance(value, (str, bytes, list, tuple, dict, set, frozenset)) and len(value) == 0)


def date(value: object, fmt: str = '%Y-%m-%d') -> bool:
    if not isinstance(value, str):
        return False
    try:
        return datetime.strptime(value, fmt).strftime(fmt) == value
    except ValueError:
        return False


def indian_phone(value: object) -> bool:
    """Check common Indian mobile number syntax."""
    return isinstance(value, str) and bool(re.fullmatch(r'(?:\+91)?[6-9][0-9]{9}', value))


def pin_code(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r'[1-9][0-9]{5}', value))


def username(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{2,29}', value))


def file_extension(value: object, allowed: list[str] | tuple[str, ...]) -> bool:
    from pathlib import PurePath
    return isinstance(value, str) and bool(PurePath(value).suffix) and PurePath(value).suffix.lower().lstrip('.') in {x.lower().lstrip('.') for x in allowed}


def length(value: object, minimum: int = 0, maximum: int | None = None) -> bool:
    try:
        size = len(value)
    except TypeError:
        return False
    return size >= minimum and (maximum is None or size <= maximum)


def number_range(value: object, minimum: int | float, maximum: int | float) -> bool:
    if not numeric(value):
        return False
    try:
        number = Decimal(str(value).strip().replace("_", ""))
        return Decimal(str(minimum)) <= number <= Decimal(str(maximum))
    except (InvalidOperation, ValueError):
        return False


def regex(value: object, pattern: str) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(pattern, value))


def required(value: object) -> bool:
    return not empty(value) and not (isinstance(value, str) and not value.strip())


def uuid(value: object) -> bool:
    import uuid as uuid_module
    try:
        return isinstance(value, str) and str(uuid_module.UUID(value)) == value.lower()
    except ValueError:
        return False


def hex_color(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r'#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})', value))


# Additional scalar and collection validators (0.5.0).
def boolean(value: object) -> bool:
    return type(value) is bool


def string(value: object) -> bool:
    return isinstance(value, str)


def list_type(value: object) -> bool:
    return isinstance(value, list)


def dictionary(value: object) -> bool:
    return isinstance(value, dict)


def tuple_type(value: object) -> bool:
    return isinstance(value, tuple)


def null(value: object) -> bool:
    return value is None


def positive(value: object) -> bool:
    return numeric(value) and (value if type(value) is int else float(value)) > 0


def negative(value: object) -> bool:
    return numeric(value) and (value if type(value) is int else float(value)) < 0


def even(value: object) -> bool:
    return type(value) is int and value % 2 == 0


def odd(value: object) -> bool:
    return type(value) is int and value % 2 != 0


def digits(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9]+", value))


def lowercase(value: object) -> bool:
    return isinstance(value, str) and value.islower()


def uppercase(value: object) -> bool:
    return isinstance(value, str) and value.isupper()


def ascii_text(value: object) -> bool:
    return isinstance(value, str) and value.isascii()


def starts_with(value: object, prefix: str) -> bool:
    return isinstance(value, str) and value.startswith(prefix)


def ends_with(value: object, suffix: str) -> bool:
    return isinstance(value, str) and value.endswith(suffix)


def contains(value: object, substring: str) -> bool:
    return isinstance(value, str) and substring in value


def slug(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value))


def hexadecimal(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-fA-F]+", value))


def binary(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[01]+", value))


def octal(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[0-7]+", value))


def time(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?", value))


def iso_datetime(value: object) -> bool:
    if not isinstance(value, str) or not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}", value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00") if value.endswith("Z") else value)
        return True
    except ValueError:
        return False


def ip(value: object) -> bool:
    return ipv4(value) or ipv6(value)


def port(value: object) -> bool:
    if type(value) is int:
        return 1 <= value <= 65535
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9]{1,5}", value)) and 1 <= int(value) <= 65535


def mac_address(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9A-Fa-f]{2}([:-])(?:[0-9A-Fa-f]{2}\1){4}[0-9A-Fa-f]{2}", value))


def domain(value: object) -> bool:
    return isinstance(value, str) and _domain(value)


def json_text(value: object) -> bool:
    """Check JSON syntax; reject NaN and Infinity tokens."""
    from ._json import loads
    if not isinstance(value, str):
        return False
    try:
        loads(value)
        return True
    except (ValueError, RecursionError):
        return False


def one_of(value: object, choices: list | tuple | set | frozenset) -> bool:
    return any(value == choice for choice in choices)


def unique(value: object) -> bool:
    """Check list or tuple uniqueness, including unhashable JSON objects."""
    if not isinstance(value, (list, tuple)):
        return False
    try:
        return len(set(value)) == len(value)
    except TypeError:
        return all(item not in value[:i] for i, item in enumerate(value))


def all_items(value: object, check: Callable[[object], bool]) -> bool:
    return isinstance(value, (list, tuple)) and all(check(item) for item in value)


def has_keys(value: object, keys: list[str] | tuple[str, ...]) -> bool:
    return isinstance(value, dict) and all(key in value for key in keys)


__all__ = [
    'email',
    'phone',
    'url',
    'password',
    'ipv4',
    'ipv6',
    'integer',
    'numeric',
    'alphabetic',
    'alphanumeric',
    'empty',
    'date',
    'indian_phone',
    'pin_code',
    'username',
    'file_extension',
    'length',
    'number_range',
    'regex',
    'required',
    'uuid',
    'hex_color',
    'boolean',
    'string',
    'list_type',
    'dictionary',
    'tuple_type',
    'null',
    'positive',
    'negative',
    'even',
    'odd',
    'digits',
    'lowercase',
    'uppercase',
    'ascii_text',
    'starts_with',
    'ends_with',
    'contains',
    'slug',
    'hexadecimal',
    'binary',
    'octal',
    'time',
    'iso_datetime',
    'ip',
    'port',
    'mac_address',
    'domain',
    'json_text',
    'one_of',
    'unique',
    'all_items',
    'has_keys',
]

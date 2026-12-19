# API reference

All functions below return a boolean. Invalid configuration and exceptions from custom predicates can propagate. Inputs are not sanitized or transformed. Use resource limits for untrusted data.

| Validator | Behavior |
|---|---|
| `email(value)` | Common ASCII email syntax; no mailbox lookup. |
| `phone(value)` | 7–15 ASCII digits with optional leading plus. |
| `url(value)` | Common HTTP(S) URL format; no network request. |
| `password(value, min_length=8)` | Length and character composition only; not a guarantee of security. |
| `ipv4(value)` | IPv4 address syntax. |
| `ipv6(value)` | IPv6 address syntax. |
| `integer(value)` | Python int or signed ASCII integer string; no bool. |
| `numeric(value)` | Finite float-compatible strings and numbers; no bool. |
| `alphabetic(value)` | Nonempty Unicode letters. |
| `alphanumeric(value)` | Nonempty Unicode letters and digits. |
| `empty(value)` | None or supported zero-length containers. |
| `date(value, fmt='%Y-%m-%d')` | Date string matching the given strptime format exactly. |
| `indian_phone(value)` | Common Indian mobile syntax; optional +91. |
| `pin_code(value)` | Six-digit Indian postal code syntax, not actual existence. |
| `username(value)` | 3–30 ASCII letters, digits or underscores, starting with a letter. |
| `file_extension(value, allowed)` | Final filename suffix, case-insensitive; not file content. |
| `length(value, minimum=0, maximum=None)` | Inclusive item/character count bounds. |
| `number_range(value, minimum, maximum)` | Inclusive numeric range, using decimal comparison. |
| `regex(value, pattern)` | Full match against a trusted regex pattern. |
| `required(value)` | Not empty or whitespace-only. |
| `uuid(value)` | Canonical hyphenated UUID syntax. |
| `hex_color(value)` | Three or six hexadecimal color digits after #. |
| `boolean(value)` | Exact bool type. |
| `string(value)` | String instance. |
| `list_type(value)` | List instance. |
| `dictionary(value)` | Dict instance. |
| `tuple_type(value)` | Tuple instance. |
| `null(value)` | None only. |
| `positive(value)` | Finite number greater than zero. |
| `negative(value)` | Finite number below zero. |
| `even(value)` | Even Python integer, excluding bool. |
| `odd(value)` | Odd Python integer, excluding bool. |
| `digits(value)` | Nonempty ASCII digit string. |
| `lowercase(value)` | Python str.islower behavior. |
| `uppercase(value)` | Python str.isupper behavior. |
| `ascii_text(value)` | ASCII-only string (including empty). |
| `starts_with(value, prefix)` | String begins with supplied prefix. |
| `ends_with(value, suffix)` | String ends with supplied suffix. |
| `contains(value, substring)` | String contains supplied substring. |
| `slug(value)` | Lowercase alphanumeric groups separated by single hyphens. |
| `hexadecimal(value)` | Nonempty hexadecimal digits; no 0x prefix. |
| `binary(value)` | Nonempty zero/one digits. |
| `octal(value)` | Nonempty octal digits. |
| `time(value)` | 24-hour HH:MM or HH:MM:SS. |
| `iso_datetime(value)` | ISO-like date/time string with T separator. |
| `ip(value)` | IPv4 or IPv6 syntax. |
| `port(value)` | Integer or 1–5 ASCII digits, range 1–65535. |
| `mac_address(value)` | Six two-digit hex groups, consistent colon or hyphen separators. |
| `domain(value)` | Common ASCII dotted domain syntax, no DNS lookup. |
| `json_text(value)` | JSON syntax excluding nonstandard NaN/Infinity tokens. |
| `one_of(value, choices)` | Equality against an allowed choice. |
| `unique(value)` | Distinct list/tuple items; supports unhashable objects. |
| `all_items(value, check)` | All list/tuple items pass the supplied predicate. |
| `has_keys(value, keys)` | Dict includes every specified key. |

## Structured validation

- Rule(check, message): reusable predicate.
- Schema(fields, cross_rules=(), allow_extra=True): validate mappings.
- Field(rules, optional=False, nullable=False): independent missing/null policies.
- ListSchema(items, minimum=0, maximum=None): validate list items and length.
- CrossRule(check, message): cross-field rule evaluated after field checks.
- Validator(value): fluent checks; validate() returns Result.
- Result.errors: mapping of paths to messages; valid and raise_for_errors() are available.
- ValidationError: exposes errors without including original input values in its default message.
- validate_argument(schema, argument='data'): validate a named sync/async function argument.
- validate_json_file(path, schema): validate JSON document with a ValidPyKit schema.
- validate_csv_file(path, schema): header-based CSV validation, cells stay strings.

See README for optional integrations and examples. Error paths reserve dots, brackets and the root key $. Custom rule messages should not include secret values.

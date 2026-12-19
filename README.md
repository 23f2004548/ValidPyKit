# ValidPyKit

**Version 1.0.0** — formerly the local ValidPy project. The PyPI name validpy belongs to another project; this release uses the distinct distribution, import and CLI name validpykit.

A dependency-free Python 3.10+ validation library (version 1.0.0).

## Install locally

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Usage

```python
from validpykit import validate
print(validate.email('hello@example.com'))
print(validate.phone('+919876543210'))
print(validate.date('2024-02-29'))
```

Validators: email, phone, url, password, ipv4, ipv6, integer, numeric, alphabetic, alphanumeric, empty, date.

Email and URL checks cover common formats only, not existence or reachability. Phone checks syntax only, not country-specific validity. Password checks composition, not actual security. Dates default to YYYY-MM-DD. Empty means None or a zero-length supported container; whitespace and zero are not empty. Numeric accepts finite float-compatible strings and numbers, excluding booleans.

Licensed under MIT. See the repository for release and publishing status.

## Version 0.2.0

Adds ten validators: `indian_phone`, `pin_code`, `username`, `file_extension`, `length`, `number_range`, `regex`, `required`, `uuid`, and `hex_color`.

```python
from validpykit import validate, Schema, Rule
schema = Schema({'email': [Rule(validate.email, 'Invalid email')]})
result = schema.validate({'email': 'bad'})
print(result.valid)  # False
print(result.errors)  # {'email': ['Invalid email']}
```

Validators check formats, not real-world existence or file contents. Schema ignores unspecified fields, treats missing fields as None, and runs every rule. Custom rule exceptions and invalid regex patterns propagate to the caller. Use trusted regex patterns. Username accepts 3–30 ASCII letters/digits/underscores, starting with a letter. UUID accepts canonical hyphenated strings; hex colors accept 3 or 6 digits. See LICENSE for the MIT license.

## Command-line interface (0.3.0)

Install with `python -m pip install -e .` then run:

```sh
validpykit --help
validpykit email hello@example.com
validpykit ip ::1
validpykit pin_code 800001 --json
validpykit number_range 25 --minimum 18 --maximum 60
validpykit check data.json
```

`python -m validpykit` is an equivalent entry point. `check` checks JSON syntax only, not a field schema. Exit codes: 0 valid, 1 invalid, 2 usage or file error. CLI values are strings. Avoid entering real passwords on the command line because shell history may retain them.

## Fluent validation (0.4.0)

```python
from validpykit import Validator
result = Validator("hello@example.com").required().email().max_length(100).validate()
print(result.valid, result.errors)
```

Chain methods: required, email, phone, url, username, min_length, max_length,
number_range, type_is, regex, custom, and validate. Methods append checks to the
same Validator instance; all checks run at validation time. type_is checks the
exact type rather than subclasses. Custom predicates must accept arbitrary
inputs and return booleans; exceptions are propagated.

## Nested schemas

```python
from validpykit import Schema, Rule, validate
schema = Schema({"user": Schema({"email": [Rule(validate.email, "Invalid email")]})})
result = schema.validate({"user": {"email": "bad"}})
print(result.errors)  # {'user.email': ['Invalid email']}
result.raise_for_errors()  # raises validpykit.ValidationError
```

Nested object schemas are required unless wrapped using Field. Array schemas are supported with ListSchema. Field names must be nonempty and cannot include dots, brackets,
or be the reserved root key "$". Unknown fields are ignored unless allow_extra=False. Non-object input
returns a root error. Validation does not coerce or sanitize data.

## Decorators

```python
from validpykit import validate_argument
@validate_argument(schema)
def create_user(data):
    return data
```

The decorator raises ValidationError before calling the function if validation
fails. It supports synchronous and asynchronous functions and named arguments.

## Flask (optional)

Install with `python -m pip install -e ".[flask]"`.

```python
from flask import Flask, request
from validpykit.integrations.flask import validate_json
app = Flask(__name__)

@app.post("/register")
@validate_json(schema)
def register():
    return {"ok": True}
```

The decorator returns HTTP 422 with an errors mapping on failure. Use
request.get_json() inside the view for the original body. Supports synchronous views.

## FastAPI (optional)

Install with `python -m pip install -e ".[fastapi]"`.

```python
from fastapi import FastAPI, Depends
from validpykit.integrations.fastapi import json_body
app = FastAPI()

@app.post("/register")
async def register(data: dict = Depends(json_body(schema))):
    return {"ok": True}
```

The dependency returns the original parsed object or raises HTTP 422 with details.
It does not generate OpenAPI request schemas. Treat these validators as input
format checks, not authentication, authorization, sanitization, or proof of identity.

Core runtime has no third-party dependencies. Framework extras are optional.
For framework tests install Flask, FastAPI, and httpx in your development
environment; tests for absent frameworks skip automatically.

## Version 0.5.0

54 boolean validators total, including these 32 additions:

- Types: boolean, string, list_type, dictionary, tuple_type, null.
- Numbers: positive, negative, even, odd.
- Text: digits, lowercase, uppercase, ascii_text, starts_with, ends_with, contains, slug.
- Formats: hexadecimal, binary, octal, time, iso_datetime, ip, port, mac_address, domain, json_text.
- Collections: one_of, unique, all_items, has_keys.

Even and odd require Python integers (not strings or bool). Time requires HH:MM
or HH:MM:SS. Port accepts 1–65535. Unique uses hashing for hashable values and
equality comparison otherwise. This is a format/structure toolkit, not a
security filter or a guarantee of real-world existence.

### Arrays, optional and nullable fields, cross-field checks

```python
from validpykit import Schema, ListSchema, Field, CrossRule, Rule, validate

schema = Schema({
    "users": ListSchema(Schema({
        "email": [Rule(validate.email, "Invalid email")],
        "nickname": Field([Rule(validate.username, "Invalid username")],
                           optional=True, nullable=True)
    }), minimum=1),
}, allow_extra=False)

result = schema.validate({"users": [{"email": "bad"}]})
print(result.errors)  # {'users[0].email': ['Invalid email']}
```

Field(optional=True) allows an absent key. Field(nullable=True) allows an
explicit None. Plain rules retain previous missing-field behavior.
CrossRule accepts an entire mapping and only runs if field validation passes.
Cross-rule errors use the root key "$". Cross predicates must handle optional
fields appropriately. Array length and item errors are collected independently.

### JSON and CSV files

```python
from validpykit import validate_json_file, validate_csv_file, Schema, Rule, validate
schema = Schema({"email": [Rule(validate.email, "Invalid email")]})
print(validate_json_file("user.json", schema).errors)
print(validate_csv_file("users.csv", schema).errors)
```

These functions use ValidPyKit schemas, not the JSON Schema specification. CSV
cells remain strings; row indices count records after the header, not physical
file lines. JSON loads into memory; CSV processes one row at a time. File access
errors propagate. Do not use unbounded untrusted inputs without resource limits.

### Development and CI

```sh
python -m pip install -e ".[dev,flask,fastapi]"
python -m coverage run -m unittest discover -s tests -v
python -m coverage report -m
python -m coverage xml
python -m build
```

The included GitHub Actions workflow runs tests, coverage reporting, and package
builds on Windows, Linux and macOS across Python 3.10, 3.12 and 3.13 when pushed
to a GitHub repository.

## Installation and releases

Install the source directly from GitHub:

```bash
python -m pip install git+https://github.com/23f2004548/ValidPyKit.git
```

After the release is available on PyPI, use `python -m pip install validpykit`.
See [API reference](docs/API.md),
[release checklist](RELEASE.md), [contributing guide](CONTRIBUTING.md),
and [MIT license](LICENSE).

To migrate from the earlier local project, replace imports and CLI commands
from `validpy` to `validpykit`. There is no legacy import alias because that
would collide with the unrelated PyPI package.

## License

MIT, copyright 2026 ValidPyKit contributors.

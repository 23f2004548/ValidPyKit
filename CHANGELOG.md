# Changelog

## 1.0.0
- First stable version, promoted from 1.0.0rc1 after all nine GitHub CI jobs passed.
- Added official GitHub project links and manually triggered PyPI Trusted Publishing workflow.
- Preserved all 54 validators and existing public API.

## 1.0.0rc1
- Renamed the distribution, module, and CLI from ValidPy to ValidPyKit to avoid a collision on PyPI.
- MIT license, package metadata and typed-package marker.
- Unified strict handling of nonstandard JSON constants across CLI, file and web adapters.
- Reject ambiguous backslash and empty-port URLs; validate CSV schema headers.
- Added API reference, release checklist, and regression tests.
- This is a release candidate, not an already published stable release.

## 0.5.0
- 32 additional validators (54 total).
- Array schemas, optional/nullable fields, cross-field rules and strict extra-field checks.
- JSON/CSV file validation and extended CLI.
- Hash-based uniqueness fast path and precise numeric range comparisons.
- CI workflow and coverage configuration.
- Brackets are now also reserved in schema field names.

## 0.4.0
- Fluent Validator and exact type checks.
- Nested object schemas with field paths and structured ValidationError.
- Sync/async argument decorators.
- Optional Flask and FastAPI adapters.
- Type annotations on core validation functions.
- New tests and usage documentation.
- Schema field names now reserve "." and "$" for error paths.

## 0.3.0
- CLI with JSON syntax checks, output, and exit codes.

## 0.2.0
- Ten additional validators and custom-rule schemas.

## 0.1.0
- Initial twelve validators.

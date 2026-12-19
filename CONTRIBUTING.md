# Contributing

Use Python 3.10 or newer. Clone or extract the project, create a virtual
environment, then run:

    python -m pip install -e ".[dev,flask,fastapi]"
    python -m unittest discover -s tests -v
    python -m coverage run -m unittest discover -s tests
    python -m coverage report -m

New boolean validators should return False for unsupported input types; invalid
configuration or user-defined predicate errors may raise exceptions. Add tests
for valid, invalid and boundary cases. Avoid introducing required runtime
dependencies. Document API changes and update CHANGELOG.md. Never commit
credentials or private user data.

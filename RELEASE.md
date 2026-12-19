# Release checklist

This archive is a local 1.0.0 release candidate. It is not published.

1. Confirm PyPI project name availability using the publisher's own account.
   A missing public listing does not guarantee a name can be registered.
2. Confirm the MIT copyright notice and create a GitHub repository under the
   intended account. The repository visibility is an owner decision.
3. Run the CI test matrix and review coverage, including real Flask/FastAPI tests.
4. Update project URLs in pyproject.toml to the confirmed repository.
5. Change the version in pyproject.toml, src/validpykit/__init__.py and the CLI
   version test to the chosen final version after passing release checks.
6. In a clean virtual environment install the dev extras, run the tests, then:

       python -m build
       python -m twine check dist/*

7. Check the installed package and CLI from the built wheel. Prepare TestPyPI
   or PyPI trusted publishing under the package owner's own account.
8. Publish only after the owner approves the release, and create a matching
   Git tag and release notes. Do not commit PyPI credentials to the repository.

The import module and CLI are validpykit. Do not publish this project as validpy
or use pip install validpy to obtain it: that name is another project.

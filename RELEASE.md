# Release checklist

The public repository is https://github.com/23f2004548/ValidPyKit.
The first intended stable PyPI release is 1.0.0.

## Configure Trusted Publishing (one-time owner action)

1. On GitHub, create an environment named `pypi` (Settings > Environments).
   Restrict deployments to the main branch and configure required reviewers;
   require manual approval before publishing.
2. Sign into the package owner's PyPI account and configure a pending Trusted
   Publisher at https://pypi.org/manage/account/publishing/ with:
   - PyPI project name: validpykit
   - GitHub owner: 23f2004548
   - GitHub repository: ValidPyKit
   - Workflow filename: publish.yml
   - Environment: pypi
3. Do not add API tokens or account credentials to GitHub or source files.
   PyPI will create the project at first successful upload. A pending publisher
   does not reserve the name.

## Publish a version

1. Confirm the release version in pyproject.toml, the package __init__.py and
   tests/test_cli.py. Update CHANGELOG.md.
2. Confirm the CI matrix is green on main.
3. In GitHub Actions, select Publish to PyPI, Run workflow, branch main,
   and enter the exact metadata version (initially 1.0.0).
4. The workflow runs all nine platform/Python test jobs, builds and checks the
   distributions, and smoke-tests the wheel. Review the pypi environment
   deployment before approving it.
5. Verify the version on PyPI, then install in a clean environment:
   `python -m pip install validpykit==1.0.0`. Run `validpykit --version`.
6. Create a corresponding Git tag and GitHub release after successful upload.

PyPI name availability is only confirmed on successful upload. Never use
`pip install validpy` to obtain this package; that is a different project.

# GitHub Repository Bootstrap SOP

## Purpose

Prepare the package so it can be unzipped locally, tested, then uploaded into a GitHub repository without hidden setup assumptions.

## Required repository files

- README.md
- LICENSE
- NOTICE.md
- CONTRIBUTING.md
- CODE_OF_CONDUCT.md
- SECURITY.md
- SUPPORT.md
- CITATION.cff
- .gitignore
- .gitattributes
- .editorconfig
- .github/workflows/ci.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .github/ISSUE_TEMPLATE files

## Initial publication sequence

1. Unzip package.
2. Run `run_full_validation.bat` or equivalent shell commands.
3. Create repository.
4. Copy package contents to repository root.
5. Commit as baseline package.
6. Tag with the package ID and revision.
7. Open a tracking issue for the next run.

## Rule

The package must document how to become a GitHub repository while also being structured like the repository it wants to become.

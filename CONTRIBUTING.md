# Contributing

## Before you start
- Read [README.md](README.md), [docs/architecture/overview.md](docs/architecture/overview.md) and [AGENTS.md](AGENTS.md)
  (rules for people and AI assistants alike).
- Open an issue first for anything larger than a small fix, and for any change to buckets, IAM, the public API or
  something that publishes to the live site.

## Branches
- `main` is the only long-lived branch. Never force-push it.
- Short branches: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`. Merge with a pull request, delete after.

## Commits
[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary`, imperative, 72 characters at most.
Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `security`.
Scopes: `resume`, `site`, `courses`, `backend`, `tf`, `logger`, `latex`, `docs`.
Example: `fix(backend): stop returning exception text from /accomplishments`. One logical change per commit.

## Checks (run before pushing; CI runs the same)
```bash
python3 -m venv .venv-dev && . .venv-dev/bin/activate
pip install -r requirements-dev.txt ruff==0.17.7
ruff format .                  # PEP 8 layout (CI runs --check)
ruff check .
python -m pytest --cov        # gate in .coveragerc
```
Tests must not touch AWS or the network: use `tmp_path` and the fakes in `tests/conftest.py`.

## Review and approval
- Every PR uses the template and needs CI green.
- Code owners ([CODEOWNERS](.github/CODEOWNERS)) review their paths. With one maintainer, the author reads the diff
  on GitHub before merging and writes what was tested.
- Changes to `backend/`, `tf/`, `.github/` or publishing code say what becomes public or writable that was not before.

## Coverage
The gate covers the data rules (ids, filenames, CSV, Lambdas, goals). New code there comes with tests. Raise
`fail_under` when coverage rises; do not lower it without a reason in the PR.

## Deploying
Steps and rollback per component are in [docs/operations/runbooks.md](docs/operations/runbooks.md). Add a line to
[CHANGELOG.md](CHANGELOG.md) under "Unreleased".

## Secrets and personal data
Never commit keys, tokens, `.pem`/`.key`, `~/.aws` content, or CPF, RG, CNPJ, address, contracts. If one leaks, rotate it
first, then remove it from history.

## New project under `projects/`
See [projects/README.md](projects/README.md).

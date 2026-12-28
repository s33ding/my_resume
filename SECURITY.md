# Security policy

This repository builds and publishes a public portfolio site on AWS (S3, CloudFront, DynamoDB, three read-only
Lambdas behind API Gateway). It holds no user accounts and no third-party data.

## Reporting a vulnerability
Do **not** open a public issue. Use a private advisory:
<https://github.com/s33ding/my_resume/security/advisories/new>

Include the affected file or URL, how to reproduce it and the impact. You will get an answer within 7 days. Fixes
are listed in [CHANGELOG.md](CHANGELOG.md) under "Security".

## Supported versions
Only `main`. There are no release branches.

## Scope
In scope: the code here, `backend/template.yaml` (IAM policies, API), `tf/`, the workflows, and the public pages and API
at `roberto.levav.it`. Out of scope: AWS, GitHub and other third-party services (report those upstream).

## How security is handled
| Area | Control | Where |
|---|---|---|
| Secrets | No keys in git; AWS access through named profiles in `~/.aws`; GitHub token from `gh` or the environment | `.gitignore`, [threat model](docs/security/threat-model.md) |
| Secret scanning | gitleaks on the full history in CI | `.github/workflows/ci.yml` |
| Least privilege | Lambda policies: DynamoDB read on one table each; the sync Lambda may only `PutObject` one key | `backend/template.yaml` |
| Public data | Only `NextGoal` items are returned; errors return no detail; tests cover both | `backend/src/`, `tests/unit/test_lambdas.py` |
| Personal data | CPF, RG, CNPJ, address and contracts are never written to the repository; a test scans the resume data | [data dictionary](docs/data/data-dictionary.md) |
| SAST | CodeQL (Python, workflows), ruff security rules (`S`) | `.github/workflows/codeql.yml`, `ruff.toml` |
| SCA | pip-audit weekly on every requirements file, Dependabot, dependency review on PRs | `.github/workflows/ci.yml`, `.github/dependabot.yml` |
| SBOM | SPDX JSON on every CI run | `.github/workflows/ci.yml` |
| Supply chain | Actions pinned to commit SHAs; OpenSSF Scorecard weekly | `.github/workflows/` |

## Settings to turn on in GitHub (owner only)
1. Account: two-factor authentication.
2. Settings > Code security: secret scanning, push protection, Dependabot alerts and security updates.
3. Settings > Rules: ruleset for `main` (no force push or deletion, require a PR and the `ci` checks).
4. Commit signing with an SSH key: `git config commit.gpgsign true` and `gpg.format ssh`, key added as a signing key.

## AWS settings recommended (owner only)
Point-in-time recovery on the DynamoDB tables, versioning on bucket `s33ding`, a usage plan on the API, an AWS Budget
alert. See [backup-restore](docs/operations/backup-restore.md) and [monitoring](docs/operations/monitoring.md).

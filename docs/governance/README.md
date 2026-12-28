# Governance

## Roles
| Role | Holder | Responsibilities |
|---|---|---|
| Owner and maintainer | Roberto Moreira Diniz ([@s33ding](https://github.com/s33ding)) | Merges, AWS accounts, keys, ADRs |
| Code owner | same ([CODEOWNERS](../../.github/CODEOWNERS)) | Reviews by path |
| AI assistant | Kiro | Works through [AGENTS.md](../../AGENTS.md) and `.kiro/steering/`; does not push or change IAM without asking |

## Change management
1. Issue for anything larger than a small fix.
2. Short branch and pull request with the template.
3. CI green: lint, tests with coverage gate, gitleaks, pip-audit, CodeQL.
4. Owner reviews the diff; changes to `backend/`, `tf/`, `.github/` and publishing code state the effect on public exposure.
5. Merge, deploy with the [runbook](../operations/runbooks.md), line in [CHANGELOG.md](../../CHANGELOG.md).
See [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Always needs the owner
- `git push`, publishing to the live site from an automated run, deleting S3 objects or DynamoDB items.
- Creating or changing IAM users, roles, policies or access keys; making a bucket public.
- Adding a personal document or an employer name to a tracked file. Tailored resumes stay git-ignored.
- Enabling paid features (WAF, PITR on large tables, new regions).

## Traceability
Git history and PRs; CI artifacts (coverage, SBOM); CloudWatch logs of the Lambdas; the `/tmp/bak` backups created
before bulk edits (not retained).

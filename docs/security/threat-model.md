# Threat model

Scope: this repository, the AWS resources it manages, and the public site. Method: assets, entry points, threats,
controls, residual risk. Review it when a bucket policy, IAM permission or public endpoint changes.

## Assets
| Asset | Why it matters |
|---|---|
| AWS credentials (profile `s33ding`, `iesb`) | Full control of the account's data and costs |
| GitHub token (`gh`, `GITHUB_TOKEN`) | Reads private contribution counts |
| Personal documents (CPF, RG, CNPJ, address, contracts, reference letter) | Identity fraud if published |
| Job-application material (`latex/` tailored resumes) | Sensitive: reveals employers applied to |
| Public site and certificates | Reputation; must stay correct and unmodified |
| DynamoDB tables | Source of truth for courses and progress |

## Entry points
| Entry point | Exposure |
|---|---|
| `https://roberto.levav.it` (CloudFront, S3 origin) | Public, read only |
| API Gateway `/accomplishments`, `/goals` | Public, GET only, CORS `*` |
| Public git repository | Anyone can read everything committed, including history |
| Laptop | Holds `~/.aws`, `tf/terraform.tfstate`, the full certificate set |
| GitHub Actions | Runs on every PR with read-only token |

## Threats and controls
| # | Threat | Control | Residual risk |
|---|---|---|---|
| T1 | Credentials committed | `.gitignore`, gitleaks on full history in CI, no keys in code (profiles only) | Low |
| T2 | Personal document in a public PDF or the repo | Steering forbids it; test scans `config.py` for CPF/CNPJ; PR checklist | **Medium**: PDFs in `my_certificates/` are not scanned |
| T3 | Job-application files pushed to the public repo | `.gitignore` ignores everything in `latex/` except the two base resumes; history checked, no per-job file was ever committed | Low: only `git add -f` or a pasted employer name could leak it |
| T4 | API leaks internals or private PDI items | `/goals` returns only `NextGoal` items; 500 responses are generic (tests) | Low |
| T5 | API abused for cost (request flood) | On-demand services, small payloads | Low: no throttling or WAF configured; usage plan would cap it |
| T6 | Data written by someone else | Lambdas have read-only policies; site bucket writes need the profile | Low |
| T7 | Table or object deleted by mistake | CSV and PDFs in git; manual backup steps | **Medium**: PITR and versioning are off ([backup-restore](../operations/backup-restore.md)) |
| T8 | Vulnerable dependency or compromised action | pip-audit weekly, Dependabot, Actions pinned to SHA, SBOM | Low |
| T9 | Stale CloudFront page shows removed content | Explicit invalidation on publish | Low (24 h worst case for other files) |
| T10 | Terraform state lost or leaked | Ignored by git | **Medium**: local only, no copy; holds resource ids |

## Public buckets
`robertomdiniz`, `s33ding` and `s33ding-progress` allow `s3:GetObject` to everyone by design (static site, certificate
links). Never put anything private in them. Block Public Access is off on purpose; any new private bucket must keep it on.

## Review log
| Date | Change |
|---|---|
| 2026-12 | Per-job resumes git-ignored (T3). First model. `/accomplishments` stopped returning `str(exception)` in 500 responses (needs `sam deploy`). |

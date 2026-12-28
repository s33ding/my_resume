# Backup and restore

## What holds the data
| Data | Primary | Copy today | Gap |
|---|---|---|---|
| Courses | DynamoDB `s33ding-accomplishments` | `accomplishments.csv` in git | Point-in-time recovery is **off** |
| Progress history | DynamoDB `ProgressTracker` | none | PITR **off**, no export |
| Transcript | DynamoDB `s33ding-iesb-historic` | source PDF (outside the repo) | PITR **off** |
| Certificate PDFs | S3 `s33ding` | `my_certificates/` in git | Bucket versioning **off** |
| Site pages | S3 `robertomdiniz` | regenerated from git by `main.py` | none (rebuildable) |
| Terraform state | `tf/terraform.tfstate` on the laptop (git-ignored) | none | Local only. Losing it means `terraform import` again |

Checked on 2026-12 with `describe-continuous-backups` and `get-bucket-versioning`.

## Manual backup (before any edit, group or delete)
```bash
mkdir -p /tmp/bak
cp my_certificates/learning_records/accomplishments.csv /tmp/bak/
for t in s33ding-accomplishments ProgressTracker s33ding-iesb-historic; do
  aws dynamodb scan --table-name "$t" --profile s33ding --region us-east-1 > "/tmp/bak/$t.json"
done
```

## Restore
- **Courses table lost:** `python3 -c "from portfolio/courses_db import migrate_csv_to_dynamodb as m; m('my_certificates/learning_records/accomplishments.csv','s33ding-accomplishments')"`. Ids are deterministic, so this restores the same ids.
- **Progress table lost:** re-create with `projects/s3-progress-logger/install.py`, then load the scan from `/tmp/bak` (there is no committed copy).
- **Site lost:** `python3 main.py`.
- **Certificate PDFs lost in S3:** `aws s3 sync my_certificates s3://s33ding/accomplishments --acl public-read --profile s33ding` (or `main.py`).

## Recommended (not done, needs owner approval)
Enable point-in-time recovery on the three tables and versioning on `s33ding`; both cost cents at this size.
Keep a copy of the Terraform state in a private versioned bucket.

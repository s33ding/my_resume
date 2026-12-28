# 0002: DynamoDB is the source of truth for courses

- Status: Accepted (2026-12)
- Area: data

## Context
Courses started as a CSV. The API and the dashboard need them in AWS, and the PDFs live in S3. Three copies drift apart.

## Decision
`s33ding-accomplishments` is the source of truth. Every add, edit, group or removal is written there, and the same
change is made to `accomplishments.csv` (kept in git as the readable copy) and to the S3 object. `add_certificate.py`
does the three in one idempotent run.

## Consequences
- The API reads the table directly.
- The CSV is a backup that can rebuild the table (`migrate_csv_to_dynamodb`).
- Editing the CSV alone is a bug. Tests check the CSV shape and id uniqueness.
- PITR is off today; see [backup-restore](../operations/backup-restore.md).

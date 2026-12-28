# Case study: keeping a portfolio's evidence consistent

One page for a reader who wants the engineering, not the resume. Everything here can be checked in this repository.

## Problem
A resume claims skills. The proof is about 80 courses and certificates that live in four places: a PDF in S3, a row in
a CSV, an item in DynamoDB, and a line on a public page. Edited by hand, the four drift apart, and a broken link or a
missing course on a resume costs credibility.

## Who uses it
- **Visitors** read static pages and a small read-only API.
- **The owner** adds a course with one command and expects the four places to agree.

## Data flow
```mermaid
flowchart LR
  pdf[Certificate PDF] --> add[add_certificate]
  add --> s3[(S3: proof PDF)]
  add --> csv[(CSV in git)]
  add --> ddb[(DynamoDB: source of truth)]
  csv --> pages[publish_site: static pages]
  ddb --> api[Lambda API: courses, goals]
  pages --> cf[CloudFront]
  verify[verify_sync] -. compares .-> csv
  verify -. compares .-> ddb
```
- **Authoritative store:** DynamoDB ([ADR 0002](adr/0002-dynamodb-source-of-truth-for-courses.md)). The CSV is the
  readable copy in git and can rebuild the table.
- **Identity:** `id = uuid5(name | date)` ([ADR 0003](adr/0003-deterministic-ids.md)).

## What happens when a step fails
The four writes are not one transaction. They run in a fixed order (S3, CSV, DynamoDB, publish) and each is safe to
repeat:

| Step | Repeat behaviour |
|---|---|
| Upload PDF | Same key, same content: overwritten |
| CSV row | Skipped when a row with the same name and date exists (tested) |
| DynamoDB item | `put_item` on the same id: overwritten |
| Publish pages | Rebuilt from the CSV and invalidated again |

If the command stops half way, run it again. To find out whether the stores agree, run
`python3 -m portfolio.verify_sync` (read only). It compares the ids the CSV produces with the table and reports
courses missing on either side or with different fields; it exits with 1 on drift. Last run: 80 courses in the CSV,
80 items in DynamoDB, in sync. Hours are compared as numbers because the table holds `2.0` where the CSV says `2`.

What this does not give: atomic writes across the stores, a lock against two runs at once, or protection against a
wrong value typed on purpose. Editing an existing row is a manual change in the CSV and in DynamoDB
([runbook](operations/runbooks.md)).

## Design choices and trade-offs
| Choice | Why | Cost |
|---|---|---|
| Static pages plus a read-only API | No server, near-zero cost ([ADR 0001](adr/0001-static-site-on-s3-cloudfront.md)) | Pages are stale until published |
| Only `NextGoal` items are public | The rest of the study plan is private ([ADR 0004](adr/0004-read-only-public-api-for-goals.md)) | A wrong flag publishes an item |
| One repository with `projects/` | One CI and one set of docs ([ADR 0005](adr/0005-monorepo-portfolio.md)) | The history of two repositories is merged |

## Evidence
- 80 tests, 75% coverage on the modules that hold the data rules; no test touches AWS (fakes in `tests/conftest.py`).
- `ruff` (PEP 8, imports, naming, security rules) and `ruff format --check`.
- CI: CodeQL, gitleaks on the full history, pip-audit, SBOM, OpenSSF Scorecard. The workflows are in the repository;
  they show results on GitHub after the first push.
- Documentation: [architecture](architecture/overview.md), [threat model](security/threat-model.md),
  [runbooks](operations/runbooks.md), [backup and restore](operations/backup-restore.md), ADRs.

## What this case does not show
It is a small, single-owner system. It does not show warehouse modelling, large-scale Spark jobs, Kafka streaming or
orchestration at volume. Those come from work experience: see the resume and the course proofs.

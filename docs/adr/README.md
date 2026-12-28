# Architecture decision records

One file per decision: context, decision, consequences. Add `NNNN-title.md` for every decision that is hard to
reverse (storage, public exposure, identity, runtime). Never edit an accepted ADR: write a new one that supersedes it.
These record decisions already in place; the date is when they were written down.

| # | Decision | Status |
|---|---|---|
| [0001](0001-static-site-on-s3-cloudfront.md) | Static site on S3 and CloudFront, regenerated from local data | Accepted |
| [0002](0002-dynamodb-source-of-truth-for-courses.md) | DynamoDB is the source of truth for courses; CSV and S3 move with it | Accepted |
| [0003](0003-deterministic-ids.md) | Deterministic course ids from name and date | Accepted |
| [0004](0004-read-only-public-api-for-goals.md) | Public read-only API that exposes only `NextGoal` items | Accepted |
| [0005](0005-monorepo-portfolio.md) | One portfolio repository with projects under `projects/` | Accepted |
| [0006](0006-job-tailored-resumes-from-documented-sources.md) | Job-tailored resumes built only from documented sources | Accepted |

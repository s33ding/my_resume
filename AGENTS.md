# AGENTS.md

Notes for AI assistants (Kiro, Claude) working in this repository. Read this first.
The detailed rules are in `.kiro/steering/`; this file is the short version.

## Environment
- Laptop: Fedora Linux. Python 3.13+, `pdflatex` (TeX Live), `pdftotext`, `gh` logged in as `s33ding`, AWS CLI, SAM CLI, Terraform.
- AWS: **always** `--profile s33ding --region us-east-1`. Never `default`. The `iesb` profile is only for Bedrock text.
- The owner writes in Portuguese (BR) and English. Reply in the language of the question. Docs and code are English.

## Commands
```bash
ruff check . && python -m pytest --cov      # checks; no network, no AWS
python3 -m portfolio.publish_site         # after any course change: pages + CloudFront invalidation
python3 -m portfolio.add_certificate ...  # or the /add-certificate skill
python3 -m portfolio.pdi_goal add|progress|list
# PDI progress, one command (partial name; back-dated: "ontem à noite" = --days-ago 1 --at 22:00):
python3 -m portfolio.pdi_goal progress "model validation" 85 --days-ago 1 --at 22:00 --publish
python3 main.py                             # full rebuild; also syncs all certificates. Avoid for a course change
```

## Rules that must not be broken
1. A course change moves together in four places: PDF in S3, CSV row, DynamoDB item, published pages. IDs only from `make_accomplishment_id`. Keep the header spelling `plataform`.
2. Back up (`/tmp/bak/`) before editing, grouping or deleting courses.
3. Resumes (including per-job ones) use only facts in `config.py`, `accomplishments.csv`, the company docs and the reference letter. Missing requirement → list it as a gap. See `job-tailored-resume.md`.
4. Never write CPF, RG, CNPJ, home address or the financial client's name in any file.
5. Only `NextGoal=true` items are public. Do not expose the rest of `ProgressTracker`.
6. Do not `git push`, change IAM, make a bucket public, delete S3 objects or DynamoDB items without asking.
7. Never upload `accomplishments.html` or `dash.html` without the CloudFront invalidation.
8. Per-job resumes in `latex/` are sensitive and git-ignored (only the two base resumes are tracked). Never `git add -f` them or copy employer or job names into tracked files (threat model T3).

## Where things are
See [docs/development/guide.md](docs/development/guide.md) (layout), [docs/operations/runbooks.md](docs/operations/runbooks.md)
(deploy, rollback, incidents) and [docs/adr/](docs/adr/README.md) (why).
`projects/s3-progress-logger/` is a separate project with its own README and requirements.

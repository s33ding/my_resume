# Open gaps

State on 2026-12 after the documentation and quality pass. Items marked **owner** need an account or repository
setting that an assistant must not change on its own.

| Area | Gap | Action | Who |
|---|---|---|---|
| Governance | No LICENSE | Choose a license, add the file | owner |
| Governance | Commits unsigned, `main` unprotected, no required review | Ruleset and signing ([SECURITY.md](../SECURITY.md)) | owner |
| Privacy | Certificate PDFs are not scanned for personal data (T2) | Review once, add a check | owner |
| Backup | PITR off on three tables, versioning off on `s33ding`, Terraform state local | Enable; copy state to a private versioned bucket | owner |
| Security | API has no throttling; no AWS Budget alert; no alarms | Usage plan, budget, Lambda error alarm | owner |
| Security | Live `/accomplishments` still returns exception text until redeployed | `cd backend && sam build && sam deploy` | owner |
| Security | GitHub secret scanning, push protection, Dependabot alerts, 2FA | Turn on in settings | owner |
| Quality | No end-to-end test against AWS; the dashboard page is only checked as a whole, not its charts | Browser test of the dashboard | next pass |
| Quality | `projects/s3-progress-logger` has no tests and builds its AWS session at import | Lazy session, then tests | next pass |
| Dev | `portfolio/site_pages.py` is 1,200 lines of HTML and JS in strings | Move to templates | next pass |
| CI | Workflows have never run on GitHub (added locally) | Push, check green, then read as "monitored" | owner |

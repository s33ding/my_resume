# 0005: One portfolio repository with projects under `projects/`

- Status: Accepted (2026-12)
- Area: repository

## Context
`my_resume` already depended on `s3-progress-logger` (same table, same bucket owner, called from `pdi_goal.py`), and
they were kept in two folders with a hard-coded path between them.

## Decision
Merge `s3-progress-logger` into `projects/s3-progress-logger/` with its history (merge commit plus a rename commit).
The root stays the resume and site; each new project goes in its own folder with a README and requirements.

## Consequences
- One CI, one set of docs, no cross-repository path.
- The logger keeps its own `requirements.txt` and can run from its folder.
- Blame and log follow the files with `git log --follow`.
- The old repository `s33ding/s3-progress-logger` should be archived with a pointer here.

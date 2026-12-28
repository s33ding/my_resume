# 0006: Job-tailored resumes built only from documented sources

- Status: Accepted (2026-12)
- Area: process

## Context
Each application needs a different emphasis. Rewriting by hand under time pressure leads to invented tools or
inflated experience.

## Decision
A steering rule (`.kiro/steering/job-tailored-resume.md`) limits every tailored resume to facts in `config.py`,
`accomplishments.csv`, the company documents and the reference letter. A requirement not found there is reported as a
gap, not written. Output stays in `latex/` and is never uploaded.

## Consequences
- Resumes are quick to produce and defensible in an interview.
- Per-job files reveal where the owner applied, so they are sensitive: `.gitignore` keeps everything in `latex/` out of
  git except the two base resumes ([threat model](../security/threat-model.md), T3). They exist on the laptop only.

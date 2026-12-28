# 0003: Deterministic course ids from name and date

- Status: Accepted (2026-12)
- Area: data

## Context
Loads must be repeatable without duplicates, and an id must be computable from the CSV alone.

## Decision
`id = uuid5(5f3c9d2a-7b1e-4e2a-9c6d-0a1b2c3d4e5f, "<name stripped>|<date stripped>")` in `make_accomplishment_id`.
No other source of ids.

## Consequences
- Re-running a load upserts the same item.
- Renaming a course or changing its date creates a new id; the old item must be deleted by hand.
- Two courses with the same name and date collide; a test fails if the CSV has such a pair.

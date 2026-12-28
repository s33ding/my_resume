# 0004: Public read-only API that exposes only `NextGoal` items

- Status: Accepted (2026-12)
- Area: security, API

## Context
The dashboard shows the courses being studied. The same table (`ProgressTracker`) also holds the rest of the personal
development plan, which is private.

## Decision
Lambda `s33ding-goals-get` scans the table and returns only items flagged `NextGoal=true` with their history. The
API is GET only, CORS `*`, no authentication, and the Lambda policy is read-only. Errors return a generic message.

## Consequences
- Anyone can read the next goals; that is intended.
- A mistaken `NextGoal=true` publishes an item; use the `next-goals` skill, which sets it only on goals.
- There is no throttling. Add a usage plan if traffic becomes a cost risk.

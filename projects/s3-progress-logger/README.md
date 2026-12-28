# s3-progress-logger

Command-line tool to track progress on any list of items (courses, books, goals) in DynamoDB and publish a chart per
item plus a homepage to a public S3 website. In this repository it is also the writer behind the "Next goals" table of
the dashboard (see [`portfolio/pdi_goal.py`](../../portfolio/pdi_goal.py)).

Live: https://s33ding-progress.s3.amazonaws.com/index.html

## How it works
```mermaid
flowchart LR
  cli[main.py menu] -- put_item --> t[(DynamoDB ProgressTracker)]
  cli -- query --> t
  cli -- Plotly HTML via Jinja2 --> s[(S3 s33ding-progress)]
  goal[portfolio/pdi_goal.py] -- put_item --> t
  goal -- generate_homepage --> cli
  t --> api[Lambda s33ding-goals-get] --> dash[dash.html]
```
Each update is a row `(ItemID, Timestamp, ProgressPercentage)`. The tool rebuilds the item page (line chart over time)
and the homepage (latest percentage per item) and uploads them with public read.

## Run
```bash
cd projects/s3-progress-logger
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python3 install.py     # once: CloudFormation stack ProgressTrackerStack (bucket s33ding-progress + table)
python3 main.py        # menu
```
Menu: 1 write progress, 2 create item, 3 delete item, 4 show published URLs (opens Firefox), 5 update all pages, 6 exit.

AWS: profile `s33ding`, region `us-east-1`, set in `main.py` and `install.py`.

## Files
| File | Purpose |
|---|---|
| `main.py` | Menu, chart and homepage generation, upload |
| `install.py` | Creates the stack (public bucket website and the table, PAY_PER_REQUEST) |
| `lambda_function.py` | Optional read-only API handler (`/api/items`, `/api/latest`, `/api/item/{id}`, `/api/combined`). Not part of the `backend/` stack and not deployed from this repository |

## Data
Table `ProgressTracker`, keys `ItemID` (hash) and `Timestamp` (range, ISO string in UTC-3). Items with `NextGoal=true`
are shown publicly on the dashboard. Details: [data dictionary](../../docs/data/data-dictionary.md).

## Known limits
- `main.py` builds its boto3 session at import, so the `s33ding` profile must exist even to import the module.
- The pages are public. Do not track anything private in an item name.
- No automated tests yet; the pure functions (graph and homepage builders) are the first candidates.

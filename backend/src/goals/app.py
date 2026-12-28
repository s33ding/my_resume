"""
Lambda handler for the "Next goals" API.

Route:
  GET /goals -> items flagged NextGoal in the ProgressTracker table
                (shared with ~/Github/s3-progress-logger), with history.

Response: {"count": n, "items": [{"name", "link", "progress", "updated",
           "history": [["YYYY-MM-DDTHH:MM:SS", pct], ...]}, ...]}
Only NextGoal items are returned; the rest of the PDI is not exposed.
"""

import json
import os
from collections import defaultdict

import boto3

TABLE_NAME = os.environ.get("PROGRESS_TABLE", "ProgressTracker")

_table = boto3.resource("dynamodb").Table(TABLE_NAME)

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "max-age=60",
}


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body),
    }


def _load_goals():
    records, flagged, links, kwargs = defaultdict(list), set(), {}, {}
    while True:
        resp = _table.scan(**kwargs)
        for item in resp.get("Items", []):
            item_id = str(item.get("ItemID", "")).strip()
            if not item_id:
                continue
            records[item_id].append(
                (str(item.get("Timestamp", "")), int(item.get("ProgressPercentage", 0)))
            )
            if item.get("NextGoal"):
                flagged.add(item_id)
            if item.get("Link"):
                links[item_id] = str(item["Link"])
        if "LastEvaluatedKey" not in resp:
            break
        kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]

    goals = []
    for item_id in sorted(flagged):
        hist = sorted(records[item_id])
        # Full timestamps (to the second), like s3-progress-logger's own graphs,
        # so several updates on the same day all show on the chart.
        goals.append(
            {
                "name": item_id,
                "link": links.get(item_id, ""),
                "progress": hist[-1][1],
                "updated": hist[-1][0][:10],
                "history": [[ts[:19], pct] for ts, pct in hist],
            }
        )
    return goals


def lambda_handler(event, context):
    try:
        goals = _load_goals()
        return _response(200, {"count": len(goals), "items": goals})
    except Exception as exc:  # noqa: BLE001 - surface error as 500
        print(f"goals error: {exc}")
        return _response(500, {"message": "Internal server error"})

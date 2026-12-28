"""
Load PDI (Plano de Desenvolvimento Individual) progress data from the
`ProgressTracker` DynamoDB table used by the s3-progress-logger project.

Each record is (ItemID, Timestamp, ProgressPercentage). For cross-plotting on
the dashboard we expose progress-update activity per month (how many progress
updates were logged each month = study effort on the PDI).
"""

from collections import defaultdict

import boto3


def load_pdi_monthly(
    table_name="ProgressTracker", profile_name="s33ding", region="us-east-1"
):
    """Return {"YYYY-MM": number_of_progress_updates}. Empty dict on error."""
    try:
        session = boto3.Session(profile_name=profile_name)
        table = session.resource("dynamodb", region_name=region).Table(table_name)
        monthly = defaultdict(int)
        kwargs = {}
        while True:
            resp = table.scan(**kwargs)
            for item in resp.get("Items", []):
                ts = str(item.get("Timestamp", ""))
                if len(ts) >= 7 and ts[4] == "-":
                    monthly[ts[:7]] += 1
            if "LastEvaluatedKey" not in resp:
                break
            kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]
        return dict(monthly)
    except Exception as exc:  # noqa: BLE001
        print(f"Could not load PDI progress from DynamoDB: {exc}")
        return {}


def load_next_goals(
    table_name="ProgressTracker", profile_name="s33ding", region="us-east-1"
):
    """Return ONLY the items flagged NextGoal (set by portfolio/pdi_goal.py),
    with their full progress history, for the "Next goals" section of dash.html.
    The rest of the PDI is not exposed.

    Each entry: {"name", "link", "progress", "updated",
    "history": [["YYYY-MM-DD", pct], ...]}.
    Empty list on error.
    """
    try:
        session = boto3.Session(profile_name=profile_name)
        table = session.resource("dynamodb", region_name=region).Table(table_name)
        records, flagged, links, kwargs = defaultdict(list), set(), {}, {}
        while True:
            resp = table.scan(**kwargs)
            for item in resp.get("Items", []):
                item_id = str(item.get("ItemID", "")).strip()
                if not item_id:
                    continue
                records[item_id].append(
                    (
                        str(item.get("Timestamp", "")),
                        int(item.get("ProgressPercentage", 0)),
                    )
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
            daily = {}
            for ts, pct in hist:  # keep the last value of each day
                daily[ts[:10]] = pct
            goals.append(
                {
                    "name": item_id,
                    "link": links.get(item_id, ""),
                    "progress": hist[-1][1],
                    "updated": hist[-1][0][:10],
                    "history": sorted(daily.items()),
                }
            )
        return goals
    except Exception as exc:  # noqa: BLE001
        print(f"Could not load next goals from DynamoDB: {exc}")
        return []

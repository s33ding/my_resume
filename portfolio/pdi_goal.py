#!/usr/bin/env python3
"""Register PDI goals (next courses) in the ProgressTracker DynamoDB table.

Same table and record shape as projects/s3-progress-logger:
  ItemID (hash), Timestamp (range, UTC-3 ISO), ProgressPercentage (int)
plus Link (the course page) and NextGoal=true, which the logger ignores.
Items flagged NextGoal are the only ones shown on dash.html ("Next goals").

Usage:
  python3 -m portfolio.pdi_goal add "Supervised Learning with scikit-learn - Datacamp" \
      --link https://www.datacamp.com/courses/supervised-learning-with-scikit-learn
  python3 -m portfolio.pdi_goal progress "Model Validation in Python - Datacamp" 35
  python3 -m portfolio.pdi_goal progress "Model Validation in Python - Datacamp" 85 \
      --days-ago 1 --at 22:00 --publish      # back-dated, then republish the dash
  python3 -m portfolio.pdi_goal list [--goals]

`add` is idempotent: if the ItemID already exists it is left untouched.
After adding, it regenerates the s3-progress-logger homepage (s33ding-progress bucket).
All AWS calls use the s33ding profile.
"""

import argparse
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta

import boto3
from boto3.dynamodb.conditions import Attr, Key

from portfolio.paths import ROOT

PROFILE = "s33ding"
REGION = "us-east-1"
TABLE = "ProgressTracker"
LOGGER_DIR = os.path.join(ROOT, "projects", "s3-progress-logger")


def _table():
    return (
        boto3.Session(profile_name=PROFILE)
        .resource("dynamodb", region_name=REGION)
        .Table(TABLE)
    )


def _now():
    # Same clock as s3-progress-logger: UTC-3, naive ISO string
    return (datetime.now(UTC) - timedelta(hours=3)).replace(tzinfo=None).isoformat()


def add_goal(item_id, link=""):
    item_id = item_id.strip()
    t = _table()
    if t.query(KeyConditionExpression=Key("ItemID").eq(item_id), Limit=1)["Items"]:
        print(f"exists, skipped: {item_id}")
        return False
    item = {
        "ItemID": item_id,
        "Timestamp": _now(),
        "ProgressPercentage": 0,
        "NextGoal": True,
    }
    if link:
        item["Link"] = link
    t.put_item(Item=item)
    print(f"added at 0%: {item_id}")
    return True


def parse_when(at=None, days_ago=0):
    """Timestamp for a back-dated log. `at` is HH:MM, YYYY-MM-DD or YYYY-MM-DD HH:MM.

    HH:MM uses today minus `days_ago`. Without `at`, the time is now (UTC-3).
    """
    if days_ago < 0:
        raise SystemExit("--days-ago must be 0 or more")
    if not at and not days_ago:
        return _now()
    now = datetime.fromisoformat(_now())
    base = now - timedelta(days=days_ago)
    try:
        if not at:
            when = base
        elif ":" in at and "-" not in at:
            h, m = at.split(":")
            when = base.replace(hour=int(h), minute=int(m), second=0, microsecond=0)
        else:
            when = datetime.fromisoformat(at.strip().replace(" ", "T"))
    except ValueError as exc:
        raise SystemExit(f"invalid --at {at!r}: {exc}") from None
    if when > now:
        raise SystemExit(f"timestamp {when.isoformat()} is in the future")
    return when.isoformat()


def _match_goal(t, text):
    """Resolve a partial, case-insensitive name to the single matching goal ItemID."""
    names, kw = set(), {"FilterExpression": Attr("NextGoal").eq(True)}
    while True:
        r = t.scan(**kw)
        names |= {i["ItemID"] for i in r["Items"]}
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    hits = sorted(n for n in names if text.lower() in n.lower())
    if len(hits) != 1:
        kind = "ambiguous" if hits else "unknown"
        raise SystemExit(f"{kind} ItemID {text!r}: {hits or sorted(names)}")
    return hits[0]


def log_progress(item_id, pct, when=None):
    item_id = item_id.strip()
    if not 0 <= pct <= 100:
        raise SystemExit("progress must be between 0 and 100")
    t = _table()
    if not t.query(KeyConditionExpression=Key("ItemID").eq(item_id), Limit=1)["Items"]:
        item_id = _match_goal(t, item_id)
    t.put_item(
        Item={"ItemID": item_id, "Timestamp": when or _now(), "ProgressPercentage": pct}
    )
    print(f"logged {pct}%: {item_id}")


def list_goals(only_next=False):
    t = _table()
    items, kw = [], {}
    while True:
        r = t.scan(**kw)
        items += r["Items"]
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    flagged = {i["ItemID"] for i in items if i.get("NextGoal")}
    latest = {}
    for i in items:
        if only_next and i["ItemID"] not in flagged:
            continue
        if (
            i["ItemID"] not in latest
            or i["Timestamp"] > latest[i["ItemID"]]["Timestamp"]
        ):
            latest[i["ItemID"]] = i
    for k, v in sorted(
        latest.items(), key=lambda kv: -int(kv[1]["ProgressPercentage"])
    ):
        print(f"{int(v['ProgressPercentage']):>3}%  {v['Timestamp'][:10]}  {k}")


def regenerate_logger_homepage():
    if not os.path.isdir(LOGGER_DIR):
        print(f"skip homepage: {LOGGER_DIR} not found")
        return
    subprocess.run(
        [sys.executable, "-c", "import main; main.generate_homepage()"],
        cwd=LOGGER_DIR,
        check=True,
        stdin=subprocess.DEVNULL,
        # the logger builds its boto3 session without a region
        env={**os.environ, "AWS_DEFAULT_REGION": REGION},
    )
    print("regenerated https://s33ding-progress.s3.amazonaws.com/index.html")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="register a goal at 0%% (shown on dash)")
    a.add_argument("item_id")
    a.add_argument("--link", default="")
    a.add_argument("--no-homepage", action="store_true")
    g = sub.add_parser("progress", help="log a new progress %% for an existing item")
    g.add_argument("item_id")
    g.add_argument("pct", type=int)
    g.add_argument("--at", help="HH:MM, YYYY-MM-DD or 'YYYY-MM-DD HH:MM' (UTC-3)")
    g.add_argument(
        "--days-ago", type=int, default=0, help="1 = yesterday (with --at HH:MM)"
    )
    g.add_argument("--no-homepage", action="store_true")
    g.add_argument("--publish", action="store_true", help="run publish_site afterwards")
    ls = sub.add_parser("list", help="latest progress per item")
    ls.add_argument(
        "--goals",
        action="store_true",
        help="only items flagged NextGoal (shown on dash)",
    )
    args = p.parse_args()
    if args.cmd == "add":
        if add_goal(args.item_id, args.link) and not args.no_homepage:
            regenerate_logger_homepage()
    elif args.cmd == "progress":
        log_progress(args.item_id, args.pct, parse_when(args.at, args.days_ago))
        if not args.no_homepage:
            regenerate_logger_homepage()
        if args.publish:
            from portfolio import publish_site

            publish_site.main()
    else:
        list_goals(only_next=args.goals)


if __name__ == "__main__":
    main()

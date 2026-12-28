"""Scheduled job: refresh the GitHub contributions used by dash.html.

Fetches daily contribution counts for one GitHub user from the public
github-contributions API, keeps ONLY monthly totals (no profile data), and
writes them as JSON to the site bucket. The dashboard reads that file instead
of calling the API from the browser on every page load.
"""

import datetime
import json
import os
import urllib.request

import boto3

GITHUB_USER = os.environ.get("GITHUB_USER", "s33ding")
START_YEAR = int(os.environ.get("START_YEAR", "2021"))
SITE_BUCKET = os.environ.get("SITE_BUCKET", "robertomdiniz")
OBJECT_KEY = os.environ.get("OBJECT_KEY", "github-contributions.json")
API = "https://github-contributions-api.jogruber.de/v4/{user}?{years}"

s3 = boto3.client("s3")


def fetch_monthly(user, start_year, end_year):
    years = "&".join(f"y={y}" for y in range(start_year, end_year + 1))
    req = urllib.request.Request(
        API.format(user=user, years=years), headers={"User-Agent": "s33ding-dash-sync"}
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    monthly = {}
    for day in data.get("contributions", []):
        if day.get("count", 0) > 0:
            ym = day["date"][:7]
            monthly[ym] = monthly.get(ym, 0) + day["count"]
    return dict(sorted(monthly.items()))


def lambda_handler(event, context):
    now = datetime.datetime.now(datetime.UTC)
    monthly = fetch_monthly(GITHUB_USER, START_YEAR, now.year)
    if not monthly:
        # Do not overwrite good data with an empty result from a failed upstream.
        raise RuntimeError("GitHub contributions API returned no data")
    body = json.dumps(
        {
            "user": GITHUB_USER,
            "updated_at": now.isoformat(timespec="seconds"),
            "monthly": monthly,
        },
        separators=(",", ":"),
    )
    s3.put_object(
        Bucket=SITE_BUCKET,
        Key=OBJECT_KEY,
        Body=body.encode(),
        ContentType="application/json",
        ACL="public-read",
        CacheControl="public, max-age=3600",
    )
    print(
        f"wrote s3://{SITE_BUCKET}/{OBJECT_KEY}: "
        f"{len(monthly)} months, total {sum(monthly.values())}"
    )
    return {"months": len(monthly), "total": sum(monthly.values())}

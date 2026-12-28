"""Monthly count of PRIVATE GitHub contributions for dash.html.

The public calendar (used live by the dashboard) shows private contributions
only as anonymous counts mixed into the total (profile setting "Include private
contributions" is on), so the dashboard plots public = calendar - private.
The private split is only visible to an authenticated request as the user,
through GraphQL `contributionsCollection.restrictedContributionsCount`, which is
an aggregate per date range, so we query one range per month.

Only the monthly counts are kept (no repository names or any other detail).
Token: $GITHUB_TOKEN, else `gh auth token` (GitHub CLI logged in as s33ding).
"""

import datetime
import json
import os
import subprocess
import urllib.request

GRAPHQL = "https://api.github.com/graphql"


def _token():
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        return tok
    return subprocess.run(
        ["gh", "auth", "token"],
        capture_output=True,
        text=True,
        check=True,
        stdin=subprocess.DEVNULL,
    ).stdout.strip()


def _query(token, query):
    req = urllib.request.Request(
        GRAPHQL,
        data=json.dumps({"query": query}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "s33ding-dash",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def load_private_monthly(start_year=2021):
    """Return {"YYYY-MM": private_contributions}; {} on error.

    Months with no private contribution are omitted.
    """
    try:
        token = _token()
        today = datetime.date.today()
        out = {}
        for year in range(start_year, today.year + 1):
            parts = []
            for m in range(1, 13):
                start = datetime.date(year, m, 1)
                if start > today:
                    break
                end = datetime.date(
                    year + (m == 12), m % 12 + 1, 1
                ) - datetime.timedelta(days=1)
                parts.append(
                    f'm{m:02d}: contributionsCollection(from:"{start}T00:00:00Z", '
                    f'to:"{end}T23:59:59Z") {{ restrictedContributionsCount }}'
                )
            if not parts:
                continue
            data = _query(token, "query { viewer { " + " ".join(parts) + " } }")[
                "viewer"
            ]
            for alias, v in data.items():
                n = int(v["restrictedContributionsCount"])
                if n:
                    out[f"{year}-{alias[1:]}"] = n
        return dict(sorted(out.items()))
    except Exception as exc:  # noqa: BLE001
        print(f"Could not load private GitHub contributions: {exc}")
        return {}


if __name__ == "__main__":
    m = load_private_monthly()
    print(len(m), "months,", sum(m.values()), "private contributions")
    print(dict(list(m.items())[-6:]))

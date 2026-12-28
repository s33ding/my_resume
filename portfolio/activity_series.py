"""Build the data behind the Activity Correlation chart.

Writes the monthly series to /tmp/activity_series.json and the statistics used
in the LLM prompt to /tmp/activity_stats.json. Run from the repository root with
``python3 -m portfolio.activity_series``. The text is written by
``portfolio.activity_analysis_llm``.
"""

import datetime
import json
import urllib.request

import pandas as pd

from portfolio import config
from portfolio import site_pages as pages
from portfolio.github_private import load_private_monthly
from portfolio.pdi import load_pdi_monthly
from portfolio.transcript import load_transcript_from_dynamodb

SERIES_PATH = "/tmp/activity_series.json"
STATS_PATH = "/tmp/activity_stats.json"
CALENDAR_API = "https://github-contributions-api.jogruber.de/v4/s33ding?{years}"
FIRST_YEAR = 2021
COLUMNS = [
    "github_public",
    "github_private",
    "github_total",
    "iesb_subjects",
    "pdi_updates",
    "courses_completed",
]


def load_public_calendar(first_year, last_year):
    """Return {"YYYY-MM": contributions} from the public calendar API.

    The calendar counts private contributions too (profile setting), so callers
    subtract the private series to get the public one.
    """
    years = "&".join(f"y={year}" for year in range(first_year, last_year + 1))
    request = urllib.request.Request(
        CALENDAR_API.format(years=years), headers={"User-Agent": "s33ding-dash"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        days = json.load(response)["contributions"]
    monthly = {}
    for day in days:
        month = day["date"][:7]
        monthly[month] = monthly.get(month, 0) + day["count"]
    return monthly


def build_rows():
    """Return one dict per month, from the first month with any activity."""
    today = datetime.date.today()
    academic = json.loads(
        pages._transcript_series_js(load_transcript_from_dynamodb())[2]
    )
    pdi = load_pdi_monthly()
    private = load_private_monthly()
    calendar = load_public_calendar(FIRST_YEAR, today.year)
    courses = (
        pd.to_datetime(
            pages.load_data(config.accomplishments_csv)["date"], errors="coerce"
        )
        .dt.strftime("%Y-%m")
        .value_counts()
        .to_dict()
    )
    months = sorted(
        set(calendar) | set(private) | set(academic) | set(pdi) | set(courses)
    )
    months = [month for month in months if month <= today.strftime("%Y-%m")]
    return [
        {
            "month": month,
            "github_public": max(0, calendar.get(month, 0) - private.get(month, 0)),
            "github_private": private.get(month, 0),
            "iesb_subjects": academic.get(month, 0),
            "pdi_updates": pdi.get(month, 0),
            "courses_completed": int(courses.get(month, 0)),
        }
        for month in months
    ]


def build_stats(rows):
    """Correlations, yearly totals and top months used in the LLM prompt."""
    frame = pd.DataFrame(rows).set_index("month")
    frame["github_total"] = frame.github_public + frame.github_private
    stats = {
        "pearson": frame[COLUMNS].corr().round(2).to_dict(),
        "spearman": frame[COLUMNS].corr(method="spearman").round(2).to_dict(),
        "yearly": frame.assign(year=frame.index.str[:4])
        .groupby("year")[COLUMNS]
        .sum()
        .astype(int)
        .to_dict(orient="index"),
        "top_github_months": frame.github_total.sort_values(ascending=False)
        .head(5)
        .to_dict(),
        "top_course_months": frame.courses_completed.sort_values(ascending=False)
        .head(5)
        .to_dict(),
        "pdi_first_month": frame.index[frame.pdi_updates > 0].min(),
        "private_first_month": frame.index[frame.github_private > 0].min(),
        "months": len(frame),
    }
    for lag in (-1, 1):
        stats[f"courses_vs_github_total_lag{lag}"] = round(
            frame.courses_completed.corr(frame.github_total.shift(lag)), 2
        )
    return stats


def main():
    rows = build_rows()
    with open(SERIES_PATH, "w", encoding="utf-8") as handle:
        json.dump(rows, handle)
    print(len(rows), rows[0], rows[-1])
    with open(STATS_PATH, "w", encoding="utf-8") as handle:
        json.dump(build_stats(rows), handle, indent=1, default=str)
    print(f"stats -> {STATS_PATH}")


if __name__ == "__main__":
    main()

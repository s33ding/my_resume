"""Ask Claude on Bedrock (IESB account, profile `iesb`) to analyse the activity data.

Input: /tmp/activity_series.json and /tmp/activity_stats.json (written by
``portfolio.activity_series``). Output: /tmp/activity_llm_out.txt.
Run with ``python3 -m portfolio.activity_analysis_llm``.

The model output MUST be checked against the stats before it goes into
data/activity_analysis.json. Claude Fable is tried first; it is not enabled for
the IESB account (agreement NOT_AVAILABLE), so Opus 4.6 answers.
"""

import datetime
import json

import boto3

SERIES_PATH = "/tmp/activity_series.json"
STATS_PATH = "/tmp/activity_stats.json"
OUTPUT_PATH = "/tmp/activity_llm_out.txt"
MODELS = [  # the first one that works answers
    "anthropic.claude-fable-5-1",
    "us.anthropic.claude-opus-4-6-v1",
]


def build_prompt(series, stats, today):
    """Return the prompt that asks for a JSON analysis of the series."""
    return f"""You are analysing a personal learning/work dashboard for Roberto Diniz (data engineer, Brasília).
Monthly series, Jan 2021 to {today:%b %Y} ({today:%b %Y} is partial, up to day {today.day}):
- github_public / github_private: GitHub contributions (private = private repos, counted per month).
- iesb_subjects: university subjects (IESB) approved or in progress that month.
- pdi_updates: progress updates logged in his study plan (tracking started 2025-07).
- courses_completed: online courses/certifications finished (some small courses are grouped into one entry, so recent months are slightly undercounted).

DATA (JSON): {json.dumps(series)}
PRE-COMPUTED STATS (use these numbers, do not recompute differently): {json.dumps(stats)}

Write a short analysis in English for the public dashboard, as JSON only:
{{"headline": "<one sentence, the main finding>",
  "findings": ["<4 to 6 bullets, each one concrete observation with numbers from the stats>"],
  "caveats": ["<2 or 3 bullets on data limits>"]}}
Rules: only claims supported by the numbers above; correlation is not causation, say so where relevant;
no praise or motivational language; plain sentences; no em-dashes."""


def ask(prompt):
    """Return (model, text) from the first model that answers, else None."""
    client = boto3.Session(profile_name="iesb").client(
        "bedrock-runtime", region_name="us-east-1"
    )
    for model in MODELS:
        try:
            response = client.converse(
                modelId=model,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"maxTokens": 1500, "temperature": 0.2},
            )
        except Exception as error:  # noqa: BLE001 - try the next model
            print("FAIL", model, str(error)[:200])
            continue
        print("MODEL", model, response["usage"])
        return model, response["output"]["message"]["content"][0]["text"]
    return None


def main():
    with open(SERIES_PATH, encoding="utf-8") as handle:
        series = json.load(handle)
    with open(STATS_PATH, encoding="utf-8") as handle:
        stats = json.load(handle)
    answer = ask(build_prompt(series, stats, datetime.date.today()))
    if answer is None:
        raise SystemExit("no model answered")
    model, text = answer
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(f"MODEL {model}\n{text}")
    print(text)


if __name__ == "__main__":
    main()

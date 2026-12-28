---
name: activity-analysis
description: Refresh the "What the data shows" analysis under the Activity Correlation chart on dash.html. Builds the monthly series (GitHub public/private, IESB, PDI, courses), asks Claude on Amazon Bedrock in the IESB account (profile iesb) for a short analysis, checks every number against the data, saves data/activity_analysis.json and republishes the dashboard.
---

# Activity analysis

Refresh the analysis block shown below **Activity Correlation — GitHub vs IESB vs
Courses** on `https://roberto.levav.it/dash.html`.

Arguments: $ARGUMENTS

## Rules

- **Profiles**: Bedrock runs in the IESB account with profile `iesb`
  (`us-east-1`). Everything else (DynamoDB, S3, CloudFront) uses `s33ding`.
- **Data sent to the model**: only the aggregate monthly counts below. Never send
  names, repositories, emails or any other IESB table data.
- **Model**: `portfolio/activity_analysis_llm.py` tries Claude Fable first
  (`anthropic.claude-fable-5-1`), then Claude Opus 4.6
  (`us.anthropic.claude-opus-4-6-v1`).
  - Fable is not enabled for the IESB account (agreement `NOT_AVAILABLE`), so
    Opus 4.6 answers today.
  - Use only models that answer. Do not request access or change Bedrock settings.
- **Never publish unchecked model output.** The model has made up trends before.
  On 2026-11-14 it said IESB subjects fell steadily since 2021, and gave the
  wrong count of months with PDI data.
- **Writing style**: plain English, no em-dashes. Correlation does not show cause,
  so say so wherever it matters.

## Data (per month)

| Field | Source |
|---|---|
| `github_public` | Public calendar (github-contributions API) minus private |
| `github_private` | GitHub GraphQL `restrictedContributionsCount`, via `gh auth token` |
| `iesb_subjects` | `s33ding-iesb-historic` transcript (subject-months, approved + in progress) |
| `pdi_updates` | Number of progress logs in `ProgressTracker` |
| `courses_completed` | `accomplishments.csv` (grouped courses count once) |

The public calendar already includes private contributions, because the profile
setting "Include private contributions" is on. That is why public = calendar
minus private.

## Steps

Run from `/home/roberto/Github/my_resume`.

1. **Build the series and stats**:

   ```bash
   python3 -m portfolio.activity_series
   ```

   It writes `/tmp/activity_series.json` and `/tmp/activity_stats.json`
   (Pearson and Spearman correlations, yearly totals, top months, lags).

2. **Ask the model**:

   ```bash
   python3 -m portfolio.activity_analysis_llm
   ```

   The JSON answer goes to `/tmp/activity_llm_out.txt`, with the model that
   answered on the first line.

3. **Check every number** in the headline, findings and caveats against
   `/tmp/activity_stats.json` and `/tmp/activity_series.json`. Recompute anything
   that is not directly in the stats with pandas. Fix or remove any claim that is
   wrong or not supported, especially trends ("declined", "steady") and causes
   ("because", "consistent with").

4. **Save** the corrected text to `data/activity_analysis.json`:

   ```json
   {"headline": "...", "findings": ["..."], "caveats": ["..."],
    "model": "<model name> (Amazon Bedrock, IESB account)",
    "data_through": "YYYY-MM-DD", "generated": "YYYY-MM-DD",
    "reviewed": "Numbers checked against the data; <what was corrected, or 'no corrections'>."}
   ```

5. **Publish**:

   ```bash
   python3 -m portfolio.publish_site
   ```

   It rebuilds `dash.html` (`_analysis_html()` reads the JSON), uploads it, and
   invalidates CloudFront.

## Verify

```bash
curl -s https://roberto.levav.it/dash.html | grep -c "What the data shows"
```

Report to me:
- the model used;
- each correction made in step 3;
- the new headline.

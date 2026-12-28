---
name: next-goals
description: Register a course as a "next goal" at 0% or log progress on one, in the ProgressTracker DynamoDB table (s3-progress-logger), then republish dash.html so the Next goals table and progress chart update. All AWS ops use the s33ding profile.
---

# Next goals

Track the courses I plan to take next. They are stored in the `ProgressTracker`
DynamoDB table used by `projects/s3-progress-logger`, and shown on
`https://roberto.levav.it/dash.html` in the **Next goals** section (links, current %
and a line chart of % over time).

Arguments: $ARGUMENTS

## Rules

- AWS profile `s33ding`, region `us-east-1`. Never the default profile.
- Only items flagged `NextGoal=true` appear on the dash. The rest of the PDI in
  `ProgressTracker` must NOT be shown on the site.
- Do not edit or delete other items in `ProgressTracker`.
- These are goals, not completed courses: do NOT add them to `accomplishments.csv`
  or `s33ding-accomplishments`. When a goal reaches 100% and I get the certificate,
  use `/add-certificate` for that.

## Data shape

One record per progress log: `ItemID` (hash, course name), `Timestamp` (range,
UTC-3 ISO, same clock as the logger), `ProgressPercentage` (int). The first record
of a goal also has `Link` (course URL) and `NextGoal=true`.

ItemID convention: `<Course name> - <Platform>`, e.g.
`Model Validation in Python - Datacamp`. Tracks: `<Track name> (Skill Track) - Datacamp`.
Use the official course title.

`--link` must open the course itself (the in-app learning page), not the public
catalog page:
- DataCamp course: `https://app.datacamp.com/learn/courses/<slug>`
- DataCamp skill track: `https://app.datacamp.com/learn/skill-tracks/<slug>`
- KodeKloud: `https://learn.kodekloud.com/learn/courses/<slug>`
- Other platforms: ask me for the URL I use when studying.

The `<slug>` is the last part of the catalog URL I send. DataCamp pages block automated fetches (403), so
take the title from the user or derive it from the URL slug and say so.

## Steps

All commands run from `/home/roberto/Github/my_resume`.

1. **Add a goal at 0%** (idempotent; skips if the ItemID exists):

   ```bash
   python3 -m portfolio.pdi_goal add "<Course> - <Platform>" --link "<course url>"
   ```

   For several goals, pass `--no-homepage` on all but the last one. Each `add`
   otherwise regenerates the logger homepage (`s33ding-progress` bucket).

2. **Log progress and republish in one command** (adds a record; the chart keeps the history):

   ```bash
   python3 -m portfolio.pdi_goal progress "<name or part of it>" <0-100> --publish
   ```

   - The name can be partial and case-insensitive (`"model validation"`), as long as it
     matches one goal. Otherwise it lists the candidates.
   - Back-dated logs ("yesterday at night", "ontem 22h"): add `--days-ago 1 --at 22:00`.
     `--at` accepts `HH:MM`, `YYYY-MM-DD` or `"YYYY-MM-DD HH:MM"` (UTC-3). If I give no
     hour, use 22:00 for "night", 12:00 for "midday", and say which hour you assumed.
   - `--publish` runs step 3 afterwards. Without it, run step 3 yourself.
   - `python3 -m portfolio.pdi_goal list --goals` shows the exact names.

   Example: "coloque Model Validation in Python com 85% ontem à noite":

   ```bash
   python3 -m portfolio.pdi_goal progress "model validation" 85 --days-ago 1 --at 22:00 --publish
   ```

3. **Republish the dashboard** (required: the page is static; done by `--publish`):

   ```bash
   python3 -m portfolio.publish_site
   ```

   It regenerates `accomplishments.html` and `dash.html`, uploads both to
   `robertomdiniz`, and invalidates CloudFront for both domains.

## Verify

```bash
python3 -m portfolio.pdi_goal list --goals
curl -s https://1j0guararl.execute-api.us-east-1.amazonaws.com/prod/goals | grep -o "<course name>[^}]*"
```

The Next goals table is filled at runtime from that API (`/goals`), so the percentage
appears on the dash without a rebuild. The static pages only need republishing for
layout or course changes.

# Runbooks

Each entry: command, how to verify, how to undo. All commands run from the repository root with the `s33ding`
profile. Details on the data are in [data-dictionary.md](../data/data-dictionary.md).

## Deploy and rollback per component
| Component | Deploy | Verify | Rollback |
|---|---|---|---|
| Course pages | `python3 -m portfolio.publish_site` | `curl -s https://roberto.levav.it/dash.html \| grep -c "<course name>"` | `git checkout <previous> -- my_certificates/learning_records site` and publish again |
| Resume (en, pt-BR) | `python3 main.py` (also syncs all certificates) | open `https://roberto.levav.it/index.html`, check the PDF | revert `config.py`, run `main.py` |
| Backend API | `cd backend && sam build && sam deploy` | `curl -s "$(grep goals_api_url config.py \| cut -d'"' -f2)"` returns `count` | `git checkout <previous> -- backend && sam build && sam deploy` |
| Infrastructure | `cd tf && terraform plan`, then `apply` | `plan` shows no changes | revert the `.tf` file, `apply` |
| Progress logger | `python3 projects/s3-progress-logger/main.py` (menu) | the `s33ding-progress` homepage lists the item | re-run option 5 "Update All Pages" |

`publish_site.py` invalidates `/accomplishments.html` and `/dash.html` on both CloudFront distributions. Never
upload these two pages without an invalidation: the default TTL is 24 hours.

## Add a course
1. `/add-certificate` skill, or `python3 -m portfolio.add_certificate --pdf ... --name ... --platform ... --platform-slug ... --date YYYY-MM-DD`.
2. `python3 -m portfolio.publish_site`.
3. Verify: `python3 -m portfolio.verify_sync` prints `in sync`; DynamoDB item exists (`aws dynamodb scan --table-name s33ding-accomplishments --select COUNT --profile s33ding --region us-east-1`), CSV has the row, live page contains the name.
Undo: `delete_item` on the `id`, remove the CSV row and the S3 object, publish again.

## Edit, remove or group courses
Back up first: `mkdir -p /tmp/bak && cp my_certificates/learning_records/accomplishments.csv /tmp/bak/` and scan the table to `/tmp/bak/`.
Edit with `update_item` on the existing `id` and the same change in the CSV. Group with `group_cover.py`, one new item
`<Topic> (N courses)`, `delete_item` for each replaced course. Publish and verify the count.

## Register a next goal or log progress
`python3 -m portfolio.pdi_goal add "<course>" --link <url>`, `progress "<course>" <pct>`, `list --goals`. Verify at
`https://roberto.levav.it/dash.html` ("Next goals").

## Build a resume for a job
Follow `.kiro/steering/job-tailored-resume.md`. Output is `latex/roberto-resume-<topic>-pt-br.tex`; compile inside
`latex/` with `pdflatex`, check `pdfinfo ... | grep Pages` is 2 or less. Nothing is uploaded.

## Incidents
| Symptom | Cause | Fix |
|---|---|---|
| Page shows old data | CloudFront TTL, or publish skipped | Run `publish_site.py`; check the invalidation id in its output |
| `ProfileNotFound` | Profile missing in `~/.aws` | Configure `s33ding`; never fall back to `default` |
| Dashboard "Next goals" empty | `/goals` Lambda error or no `NextGoal` items | `curl` the API URL; `aws logs tail /aws/lambda/s33ding-goals-get --profile s33ding --region us-east-1` |
| GitHub chart stale | Sync Lambda failed | `aws lambda invoke --function-name s33ding-github-contributions-sync /dev/stdout --profile s33ding --region us-east-1` |
| Private contributions missing | `gh` not logged in | `gh auth login` or set `GITHUB_TOKEN` |
| Duplicate course after a rerun | Name or date typed differently | Delete the extra `id`; ids come only from `make_accomplishment_id` |
| Secret committed | | Rotate it first (IAM access key or GitHub token), then remove it from history |

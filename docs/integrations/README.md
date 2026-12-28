# Integrations

| System | Used for | Auth | Called from | If it fails |
|---|---|---|---|---|
| AWS S3, DynamoDB, CloudFront, Lambda, API Gateway | Hosting, data, API | Profile `s33ding` | all scripts | Scripts stop with the boto3 error; nothing is half-published: pages upload last |
| GitHub GraphQL API | Private contribution counts per month | `gh auth token` or `GITHUB_TOKEN` | `github_private.py` | Dashboard drops the private series |
| github-contributions-api.jogruber.de | Public contribution calendar | none | Lambda `github-contributions-sync`, `activity_series.py` | Stale `github-contributions.json` |
| Amazon Bedrock (Claude), account profile `iesb` | Short analysis under the activity chart | Profile `iesb` | `activity_analysis_llm.py` | Previous `data/activity_analysis.json` stays |
| Credly | Badge links for certifications | none | `CERT_LINKS` in `config.py` | Link breaks |
| Course platforms (KodeKloud, Pluralsight, AWS Skill Builder, ...) | Original certificate URLs | none | CSV `original_link` | Link breaks, S3 copy remains |
| TeX Live (`pdflatex`), poppler (`pdftotext`) | PDF builds | local | `resume_latex.py`, `group_cover.py` | No PDF |

## Public API contract
Base URL: output `ApiBaseUrl` of stack `my-resume-backend`. CORS `*`, GET and OPTIONS only.

`GET /accomplishments` → `200 {"count": n, "items": [...]}` sorted by `date` descending.
`GET /accomplishments/{id}` → `200 {item}` or `404 {"message": "Accomplishment not found"}`.
`GET /goals` → `200 {"count": n, "items": [{"name","link","progress","updated","history":[["YYYY-MM-DDTHH:MM:SS", pct]]}]}`,
cached 60 s. Any failure → `500 {"message": "Internal server error"}`.
Contract tests: `tests/unit/test_lambdas.py`.

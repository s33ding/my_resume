# Monitoring and logs

There is no always-on service to watch. Checks are run after a publish or when something looks wrong.

## Health checks
| Check | Command | Healthy |
|---|---|---|
| Site up | `curl -sI https://roberto.levav.it/dash.html` | `200` |
| Course present | `curl -s https://roberto.levav.it/dash.html \| grep -c "<name>"` | 1 or more |
| Goals API | `curl -s <goals_api_url from config.py>` | JSON with `count` and `items` |
| Courses API | `curl -s <ApiBaseUrl>/accomplishments` | JSON with `count` |
| GitHub data | `aws s3 ls s3://robertomdiniz/github-contributions.json --profile s33ding` | modified within the last 14 days |
| Table size | `aws dynamodb describe-table --table-name s33ding-accomplishments --query Table.ItemCount` | equals CSV rows |

## Logs
| Source | Where | Retention |
|---|---|---|
| Lambda `s33ding-accomplishments-get`, `s33ding-goals-get` | CloudWatch `/aws/lambda/<name>` | default |
| Lambda `s33ding-github-contributions-sync` | CloudWatch, log group in `backend/template.yaml` | 30 days |
| CloudFront | none enabled | |
| Scripts | terminal output only | |

Read a log: `aws logs tail /aws/lambda/s33ding-goals-get --since 1h --profile s33ding --region us-east-1`.
Code logs the error text to CloudWatch and returns a generic message to the caller. Do not log tokens or full items.

## Gaps
No alarms, dashboards or cost alert exist. Suggested: a CloudWatch alarm on Lambda errors and an AWS Budget alert.

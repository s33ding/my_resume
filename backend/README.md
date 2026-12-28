# Backend — Accomplishments API (AWS SAM)

Serverless API that serves the courses/certifications stored in the
`s33ding-accomplishments` DynamoDB table.

## Architecture

```
API Gateway (prod)
   └── GET /accomplishments        → Lambda (list all, sorted by date desc)
   └── GET /accomplishments/{id}   → Lambda (fetch one by id)
                                        └── DynamoDB: s33ding-accomplishments (read-only)
   └── GET /goals                  → Lambda s33ding-goals-get (NextGoal items + history)
                                        └── DynamoDB: ProgressTracker (read-only, shared with s3-progress-logger)

EventBridge schedule rate(14 days)
   └── Lambda s33ding-github-contributions-sync
         └── S3: robertomdiniz/github-contributions.json (monthly counts, read by dash.html)
```

- Runtime: Python 3.13
- Auth: public (read-only), CORS enabled for `*`
- IAM: Lambda gets `DynamoDBReadPolicy` scoped to the table only
- GitHub sync: only `s3:PutObject`/`s3:PutObjectAcl` on `github-contributions.json`.
  Run it now with `aws lambda invoke --function-name s33ding-github-contributions-sync /dev/stdout --profile s33ding --region us-east-1`

## Layout

```
backend/
├── template.yaml                     # SAM template
├── samconfig.toml                    # deploy/build defaults (profile s33ding, us-east-1)
└── src/accomplishments/
    ├── app.py                        # Lambda handler
    └── requirements.txt
```

## Prerequisites

- AWS SAM CLI (`sam --version`)
- Docker (for `sam build --use-container` / `sam local`)
- AWS profile `s33ding` configured

## Build

```bash
cd backend
sam build
```

## Test locally

```bash
# Invoke the list handler with a synthetic API event
sam local invoke GetAccomplishmentsFunction --event events/list.json

# Or run the full API locally on http://127.0.0.1:3000
sam local start-api
curl http://127.0.0.1:3000/accomplishments
```

Local invocation reads the real DynamoDB table, so valid `s33ding`
credentials must be available in the environment.

## Deploy

```bash
cd backend
sam build
sam deploy --guided   # first time; afterwards just `sam deploy`
```

The stack exports:
- `ApiBaseUrl`
- `ListAccomplishmentsUrl`
- `GoalsUrl` → put it in `../config.py` as `goals_api_url`; dash.html fetches it at runtime
- `GetAccomplishmentsFunctionArn`

## Notes

- The DynamoDB table is **not** created by this stack; it already exists
  (defined in `../tf/dynamodb.tf` and populated via
  `../portfolio/courses_db.py`). The table name is passed in via the
  `AccomplishmentsTableName` parameter (default `s33ding-accomplishments`).

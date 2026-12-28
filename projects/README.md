# Projects

Each project lives in its own folder with a `README.md`, its own `requirements.txt` and no import from the rest of the
repository, so it can be run from its folder.

| Project | What | Stack |
|---|---|---|
| [s3-progress-logger](s3-progress-logger/README.md) | Track progress per item in DynamoDB and publish charts to S3. Feeds "Next goals" on the dashboard | Python, DynamoDB, S3, Plotly, Jinja2, CloudFormation |

New project checklist: folder + README (what, run, test, AWS resources), requirements file, an entry in this table,
an entry in `.github/dependabot.yml` and in the CI `pip-audit` loop, and an ADR if it changes public exposure.

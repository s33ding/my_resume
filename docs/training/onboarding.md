# Onboarding: take over in one afternoon

## 1. Read (30 min)
[README](../../README.md), [architecture](../architecture/overview.md), [data dictionary](../data/data-dictionary.md),
`.kiro/steering/aws-conventions.md`, [ADRs](../adr/README.md).

## 2. Set up (30 min)
```bash
git clone git@github.com:s33ding/my_resume.git && cd my_resume
python3 -m venv .venv-dev && . .venv-dev/bin/activate && pip install -r requirements-dev.txt ruff==0.17.7
ruff check . && python -m pytest --cov
aws configure --profile s33ding    # region us-east-1
```

## 3. Hands-on (1 h)
1. Run `python3 -m portfolio.pdi_goal list --goals` and compare with the "Next goals" table on the dashboard.
2. Open `config.py`, change one word in `about`, and build only the page (no upload, unlike `main.py`):
   `python3 -c "import config; from portfolio/resume_html import create_html_resume as c; c(config.resume_data, '/tmp/x.html')"`
   and open `/tmp/x.html`.
3. Read `tests/unit/test_dynamodb_func.py`, then change the date of a test course and see which ids change.
4. Dry-run the course flow on paper: which four places does `add_certificate.py` touch?

## 4. Never do
- Use the `default` AWS profile, or invent an id for a course.
- Edit the CSV without the matching DynamoDB and S3 change.
- Put CPF, RG, CNPJ, an address or a client name in any file.
- Upload `accomplishments.html` or `dash.html` without invalidating CloudFront.

## Glossary
| Term | Meaning |
|---|---|
| PDI | Individual development plan: the list of courses and their progress |
| Next goal | PDI item flagged `NextGoal=true`; the only part shown publicly |
| Bundle / grouped course | Several small courses of one platform shown as one item with a cover PDF |
| Steering | Rule files in `.kiro/steering/` that the assistant must follow |
| Skill | Step-by-step task in `.kiro/skills/` (`add-certificate`, `next-goals`, `activity-analysis`) |

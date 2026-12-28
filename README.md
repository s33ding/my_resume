# my_resume

**A personal system to plan, record and see my own development.** Courses, goals, repositories and focus in one place,
with data I can verify. Live at **[roberto.levav.it](https://roberto.levav.it)**.

*Case de engenharia de dados e cloud: um sistema que mantém a prova do meu desenvolvimento consistente, mostra para onde vai
a minha energia e leva direto ao que importa.*

![The cycle: plan, do, record, observe, adjust](docs/img/cycle.png)

## What it is for
- **Compile.** One data file and one CSV generate the site and the PDF resumes.
- **Organize the material and the PDI** (individual development plan): courses, certificates and goals in one place, kept in sync.
- **Translate.** The same data feeds English and Brazilian Portuguese; a test checks that both keep the same structure.
- **Adapt with agents.** AI agents tailor the material to each opportunity using only documented facts, and list the gaps instead of inventing.
- **See where my energy goes.** The dashboard compares GitHub (public and private), university subjects and courses, to show when my focus moves.
- **Reach goals with a clear view.** Priority goals with progress, certifications with their expiry, and shortcuts to the page I want.

## What you see
| Energy | Goals |
|---|---|
| ![Activity chart: GitHub, university and courses](docs/img/dashboard-energy.png) | ![Priority goals with progress](docs/img/dashboard-goals.png) |
| **Certifications and expiry** | **Shortcuts** |
| ![Certifications with filter and expiry](docs/img/dashboard-certifications.png) | ![Shortcuts to the pages I use](docs/img/shortcuts.png) |

## How it works
One command updates the four places a course lives in, and DynamoDB is the source of truth.

![Data flow: one command, four places](docs/img/data-flow.png)

The site is static and the API is read-only, so it is simple, cheap and easy to roll back.

![Architecture on AWS](docs/img/architecture.png)

Details: [architecture](docs/architecture/overview.md), [case study](docs/case-study.md), [decisions](docs/adr/README.md).

## Run it
```bash
git clone git@github.com:s33ding/my_resume.git && cd my_resume
python3 -m venv .venv-dev && . .venv-dev/bin/activate
pip install -r requirements-dev.txt ruff==0.17.7
aws configure --profile s33ding            # region us-east-1
ruff check . && python -m pytest --cov     # checks, no AWS needed
```

| I want to | Command |
|---|---|
| Add a course (PDF, S3, CSV, DynamoDB) | `python3 -m portfolio.add_certificate ...` |
| Check that CSV and DynamoDB agree | `python3 -m portfolio.verify_sync` |
| Register a goal or log progress | `python3 -m portfolio.pdi_goal add\|progress\|list` |
| Publish the course pages and the dashboard | `python3 -m portfolio.publish_site` |
| Rebuild everything and upload | `python3 -m portfolio.build` (or `python3 main.py`) |

`pdflatex` and `pdftotext` are needed for PDFs. Every AWS call uses the `s33ding` profile and `us-east-1`.

## Quality
92 tests that never touch AWS (76% coverage on the modules that hold the data rules), `ruff` for PEP 8, imports, naming and
security rules, and CI with CodeQL, gitleaks, pip-audit and an SBOM. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Repository layout
| Path | Contents |
|---|---|
| `portfolio/` | Python package: data (`config.py`), page generators, course pipeline, publisher, checks |
| `site/` | Generated pages, the design system (`styles.css`), fonts and AWS icons |
| `backend/` | AWS SAM stack: three Lambdas and one read-only API |
| `tf/` | Terraform for the site bucket |
| `projects/` | Self-contained projects ([s3-progress-logger](projects/s3-progress-logger/README.md)) |
| `my_certificates/` | Certificate PDFs and `learning_records/accomplishments.csv` |
| `tests/` | Unit and integration tests |
| [`docs/`](docs/README.md) | Architecture, requirements, data, operations, governance, ADRs |
| `.kiro/` | Rules and skills for the AI assistant |

## Contributing and security
[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) (report privately) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) ·
[CHANGELOG.md](CHANGELOG.md) · [onboarding](docs/training/onboarding.md)

Roberto Moreira Diniz ([@s33ding](https://github.com/s33ding)). License: none chosen yet; all rights reserved.

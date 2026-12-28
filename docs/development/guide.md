# Development guide

## Repository layout
| Path | What |
|---|---|
| `main.py` | Shortcut for `python3 -m portfolio.build` (full build, upload, certificate sync) |
| `portfolio/` | Python package, one module per concern (table below). Run its commands as `python3 -m portfolio.<module>` from the repository root |
| `site/` | Generated pages and `styles.css`, uploaded to S3 |
| `latex/` | Generated resumes and the hand-made job-tailored ones |
| `my_certificates/` | Certificate PDFs and `learning_records/accomplishments.csv` |
| `backend/` | AWS SAM stack: three Lambdas and one API ([README](../../backend/README.md)) |
| `tf/` | Terraform: site bucket and accomplishments table |
| `projects/` | Self-contained projects, one folder each |
| `tests/` | `unit/` and `integration/` (offline page builds); no network, no AWS |
| `.kiro/` | Steering rules, skills and the save hook for the Kiro assistant |
| `docs/` | This documentation |
| `scripts/` | One-off helpers: `import_history_csv.py` (overwrite the CSV from a formatted one), `install_latexlive.py` (TeX Live) |

## The `portfolio` package
| Module | Role | Command |
|---|---|---|
| `paths.py` | Repository, data and certificate locations | |
| `layout.py` | Page frame shared by the three pages: head, navbar, footer, theme switch | |
| `config.py` | Resume content (`resume_data` en, `resume_data_pt` pt-BR), file paths, bucket, API URL | |
| `build.py` | Full build and upload | `python3 -m portfolio.build` |
| `resume_html.py`, `resume_latex.py` | Resume pages and LaTeX | |
| `site_pages.py` | Course list page and dashboard | |
| `publish_site.py` | Rebuild and upload the two course pages, invalidate CloudFront | `python3 -m portfolio.publish_site` |
| `add_certificate.py`, `group_cover.py` | Certificate pipeline | `python3 -m portfolio.add_certificate ...` |
| `courses_db.py` | Deterministic ids, CSV to DynamoDB | |
| `pdi.py`, `pdi_goal.py` | Read and write the progress table | `python3 -m portfolio.pdi_goal add\|progress\|list` |
| `transcript.py`, `github_private.py` | Dashboard data sources | |
| `activity_series.py`, `activity_analysis_llm.py` | Activity chart data and its text | `python3 -m portfolio.activity_series` |
| `s3.py` | Upload and sync helpers | |

## Setup
```bash
python3 -m venv .venv-dev && . .venv-dev/bin/activate
pip install -r requirements-dev.txt ruff==0.17.7
```
PDF output needs a TeX Live install with `pdflatex` (`scripts/install_latexlive.py` installs one on Fedora) and `pdftotext`
(poppler) for `group_cover.py`. AWS commands need the `s33ding` profile in `~/.aws`.

## Checks (CI runs the same)
```bash
ruff format --check .          # PEP 8 layout; `ruff format .` fixes it
ruff check .
python -m pytest --cov        # gate in .coveragerc
```
Tests replace every AWS call with fakes (`tests/conftest.py`) and point `AWS_CONFIG_FILE` at `/dev/null`, so a test
cannot reach a real account.

## Design
`site/styles.css` is the design system and follows the Levav-IT website (`~/levav-it/website/frontend-website`): same
tokens (surfaces `#050505` to `#1c1c1f`, primary `#adc6ff`, tertiary `#38bdf8`), fonts (Orbitron for the brand, Rubik for
text, Space Mono for labels), section pattern (label, title, animated divider), glass navbar, tonal surfaces instead of
solid borders, corners of 4 to 8 px, minimum font size 14 px. Dark is the default; `data-theme="light"` is the choice a
visitor saves (`localStorage` key `theme`). Fonts live in `site/media/fonts/` and the official AWS Architecture Icons in
`site/media/aws/` (unmodified; see its README). `publish_site` and `build` upload the stylesheet, fonts and icons with
the pages, and the stylesheet is invalidated in CloudFront.

## Conventions
- AWS: profile `s33ding`, region `us-east-1`, always explicit ([aws-conventions](../../.kiro/steering/aws-conventions.md)).
- Python 3.13, PEP 8 with 88 columns (`ruff format` lays the code out, `ruff check` enforces it), `ruff.toml` (pyflakes, bug-prone pycodestyle, bandit security rules). Exceptions are listed
  per file in `ruff.toml` with the reason.
- A new reusable function goes in `portfolio/` with a docstring and a test; a script goes at the top of a folder with
  a usage block in its docstring.
- Code, comments and docs are English. The pt-BR resume text lives in `config.py`.
- Never edit `site/*.html` by hand: they are generated.

## Known technical debt
- `portfolio/site_pages.py` (about 1,200 lines) mixes data loading, HTML and JavaScript in strings; a template
  would be easier to maintain.
- The `.aws-sam` build output is ignored, but `backend/src/*/requirements.txt` are unpinned.
- No integration or end-to-end test exists; the live page check in the runbook is manual.

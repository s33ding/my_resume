# Changelog

All notable changes to this repository. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
There are no numbered releases: entries are grouped under "Unreleased" and then by date.
Sections: Added, Changed, Fixed, Removed, Security.

## Unreleased

### Added
- Dashboard: certifications can be filtered by status (valid, expiring within 12 months, expired, no expiry) and are listed
  soonest first with the exact date; priority goals (`priority_goals` in `config.py`) come first with progress cards.
- Academic performance (average 8.73/10 over 55 subjects) from the official declaration, on the resume pages, the two
  base resumes and the dashboard. The declaration PDF and its verification code are not published.
- `README.md` rewritten with the cycle, data flow, architecture and dashboard images (`docs/img/`).
- New design for the three pages (resume en and pt-BR, courses, dashboard), following the Levav-IT website: dark by
  default with a saved light theme, glass navbar, Orbitron/Rubik/Space Mono, official AWS icons (`site/media/aws/`).
  `portfolio/layout.py` holds the shared frame; `site/styles.css` was rewritten (old copy not kept in git history of
  the new file). The home page has a shortcuts block, a certifications block and a "how this site works" block.
- `publish_site` and `build` upload the stylesheet, fonts and icons; `/styles.css` is invalidated.
- `docs/presentation/`: 15-slide presentation in pt-BR (`portfolio.pdf`) built from `slides.html` by `build.sh` (headless Chromium); `roteiro.md` has the script per slide.
- `python3 -m portfolio.verify_sync`: read-only comparison of the CSV and the DynamoDB table (missing, extra, different
  fields; exit 1 on drift). `docs/case-study.md`: the engineering story of the repository in one page.
- `projects/s3-progress-logger/`: the former `s33ding/s3-progress-logger` repository, merged with its history, with its
  own README and `requirements.txt`. `projects/README.md` lists projects and the checklist for a new one.
- Documentation tree in `docs/`: architecture, requirements, data dictionary, development guide, runbooks,
  backup and restore, monitoring, threat model, integrations and API contract, governance, onboarding, ADRs 0001-0006,
  and a gap list. `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`.
- 80 tests (`tests/unit`, `tests/integration`): ids, certificate filenames and CSV append, group cover, `pdi_goal`, S3 upload and sync, CloudFront invalidation, GitHub and PDI loaders, transcript parser, course pages, offline build of the real resume and dashboard pages, the logger, both
  Lambdas, and data-integrity rules on the real CSV and resume data. Coverage 75%, gate 70%.
- CI (`ruff`, tests with coverage, gitleaks, pip-audit, SBOM, dependency review), CodeQL, OpenSSF Scorecard,
  Dependabot, issue and pull request templates, CODEOWNERS.
- `ruff.toml`, `.editorconfig`, `.gitattributes`, `pytest.ini`, `.coveragerc`, `requirements-dev.txt`.

### Changed
- GitHub Foundations no longer has an expiry date (CSV and DynamoDB): the issuer says it needs no renewal.
- Shortcuts to the case study and the documentation appear only when `docs_published` is True (they were 404 links before
  `docs/` is pushed).
- The presentation is in English, 11 slides, with no resume content.
- The dashboard no longer shows the course table (it repeated `accomplishments.html`). The rows stay hidden as the data
  source of the charts and of the CSV report, and a button links to the full list.
- Education: the IESB bachelor's degree in Data Science and Artificial Intelligence is now shown as completed
  ("Feb 2021 - 2026 (completed)") in the site and in the two base resumes (`latex/roberto-resume*.pdf`, rebuilt).
- The presentation uses the Levav-IT palette (blue and cyan) instead of the red accent.
- `add_certificate` no longer appends a second CSV row when the same course (name and date) is run again.
- Code layout: `shared_func/` became the `portfolio/` package (`python3 -m portfolio.<module>`, no `sys.path`
  edits); `config.py` and `main.py` moved into it as `portfolio/config.py` and `portfolio/build.py` (root `main.py`
  is a shortcut). Modules lost the `_func` suffix and got clearer names (`site_pages`, `resume_html`, `resume_latex`,
  `s3`, `courses_db`, `transcript`, `pdi`). Paths in `config.py` are absolute (`portfolio/paths.py`).
- Style: all Python is PEP 8 with 88 columns (`ruff format`, rules E, W, F, I, N, UP, S); CI also runs `ruff format --check`.
- `activity_series.py`, `activity_analysis_llm.py` and the build have `main()` functions and no work at import time;
  `group_cover.py` fills its LaTeX template safely; `site_pages.py` reads the analysis file through `pathlib`.
- Root helpers moved to `scripts/`: `install-latexlive.py` → `install_latexlive.py`, `dw-history.py` → `import_history_csv.py`.
- `README.md` is now the portfolio index (layout, live pages, how to add a project).
- `portfolio/pdi_goal.py` finds the logger at `projects/s3-progress-logger` relative to the repository, not at
  `~/Github/s3-progress-logger`. Steering and skill files point to the new path.
- `requirements.txt` lists what the code imports (`boto3`, `pypdf`, `qrcode[pil]`, ...); `PyPDF2` replaced by `pypdf`.
- `projects/s3-progress-logger/install.py` uses the `s33ding` profile and region explicitly.
- `.gitignore` keeps job-tailored resumes in `latex/` local (only the two base resumes are tracked) and covers `backend/.aws-sam/` (112 MB of build output), virtualenvs, coverage and key files.

### Removed
- `default-site.py` (an outdated copy of `config.py`, unreferenced) moved out of the repository to `../my_resume-archive/`.
- Compiled `__pycache__/*.pyc` files from git tracking (they stay ignored).

### Security
- `GET /accomplishments` and the logger Lambda no longer put exception text in the response body; it goes to the log.
  Needs `sam deploy` for the live API.

# Architecture overview

The repository is a personal portfolio: a static site (resume, courses, dashboard) generated from local data and
published to AWS, plus the projects behind it. Everything runs from one laptop; AWS holds the data, the public
files and a small read-only API.

## Diagram
```mermaid
flowchart LR
  subgraph PC[Laptop]
    cfg[config.py + CSV + LaTeX] --> gen[main.py / publish_site.py]
    add[add_certificate.py] --> csv[(accomplishments.csv)]
    goal[pdi_goal.py] --> pt
    log[projects/s3-progress-logger]
  end
  gen -- HTML, PDFs --> site[(S3 robertomdiniz)]
  add -- certificate PDFs --> certs[(S3 s33ding)]
  add -- upsert --> acc[(DynamoDB s33ding-accomplishments)]
  log -- history --> pt[(DynamoDB ProgressTracker)]
  log -- Plotly pages --> prog[(S3 s33ding-progress)]
  site --> cf[CloudFront roberto.levav.it / me.levav.it]
  b([Browser]) --> cf
  b -- GET /goals --> api[API Gateway + Lambda s33ding-goals-get] --> pt
  b -- GET /accomplishments --> api2[Lambda s33ding-accomplishments-get] --> acc
  ev[EventBridge, every 14 days] --> gh[Lambda github-contributions-sync] --> site
```

## Components
| Component | Where | What it does |
|---|---|---|
| Resume generator | `portfolio/config.py`, `build.py`, `resume_html.py`, `resume_latex.py` | Builds `site/index*.html`, the LaTeX sources and PDFs (en, pt-BR) from `config.py`, then uploads them |
| Course pages | `portfolio/site_pages.py`, `publish_site.py` | Builds `accomplishments.html` and `dash.html` from the CSV, DynamoDB and the GitHub data; uploads and invalidates CloudFront |
| Certificate pipeline | `portfolio/add_certificate.py`, `group_cover.py`, `courses_db.py` | One run keeps the PDF, S3 object, CSV row and DynamoDB item in step |
| Job-tailored resumes | `latex/` | Hand-built per role from the same sources; local only, never uploaded |
| Backend API | `backend/` (AWS SAM) | Three Lambdas: accomplishments (read), goals (read, `NextGoal` items only), GitHub contributions sync (writes one JSON to the site bucket) |
| Infrastructure | `tf/` | Terraform for the site bucket and the accomplishments table |
| Progress logger | `projects/s3-progress-logger/` | CLI over the `ProgressTracker` table; publishes Plotly pages to `s33ding-progress` |
| AI assistant setup | `.kiro/` | Steering rules and skills (`add-certificate`, `next-goals`, `activity-analysis`) and a save hook |

## AWS resources
Account profile `s33ding`, region `us-east-1`.

| Type | Name | Used for |
|---|---|---|
| S3 | `robertomdiniz` | Static site, public read; also `github-contributions.json` |
| S3 | `s33ding` (prefix `accomplishments/`) | Certificate PDFs, public read |
| S3 | `s33ding-progress` | Progress logger pages, public read |
| CloudFront | `E1NVC0NOL5UQX4` (`roberto.levav.it`), `E1XVPIK51EHMAD` (`me.levav.it`) | HTTPS in front of `robertomdiniz`, 24 h default TTL |
| DynamoDB | `s33ding-accomplishments` | Source of truth for courses |
| DynamoDB | `ProgressTracker` | Progress history; items with `NextGoal=true` are public |
| DynamoDB | `s33ding-iesb-historic` | Academic transcript subjects (dashboard chart) |
| Lambda + API Gateway | stack `my-resume-backend` | Read-only public API, CORS `*` |
| CloudFormation | `ProgressTrackerStack` | Created by `projects/s3-progress-logger/install.py` |

A second account, profile `iesb`, is used only to call Amazon Bedrock for the dashboard analysis text.

## Main flows
1. **Add a course.** `add_certificate.py` copies the PDF into `my_certificates/`, uploads it to S3, appends the CSV
   row, upserts the DynamoDB item. `publish_site.py` then rebuilds and uploads both pages and invalidates CloudFront.
2. **Publish the resume.** `main.py` regenerates every resume file and the course pages, uploads them, copies the PDFs to
   `~/Downloads` and syncs `my_certificates/` to S3.
3. **Next goals.** `pdi_goal.py add|log` writes to `ProgressTracker`; the browser reads `/goals` live. Only
   `NextGoal` items are returned.
4. **GitHub activity.** The public calendar comes from a public API; private counts come from the GitHub GraphQL API
   (`gh auth token`) and are stored as monthly totals only.

## Constraints
- No server and no database to run: everything is S3, DynamoDB and Lambda on-demand.
- The site is public. Personal documents (CPF, RG, CNPJ, home address) never go in any generated file.
- Static pages mean a data change is invisible until `publish_site.py` runs.

# Requirements

## Purpose
Show who Roberto is as a data engineer and architect with evidence that can be checked: a current resume in two
languages, every course and certificate with its proof, a dashboard of learning and work activity, and the projects
behind them. Secondary goal: produce a resume tailored to a job description in minutes without inventing anything.

## Why it exists
1. **Compile** the resume and the proof from one source.
2. **Organize** the material and the PDI (study plan and next goals).
3. **Translate** between English and Brazilian Portuguese from the same data.
4. **Adapt** the resume to different opportunities with agents, using only documented facts.
5. **Understand** where my energy goes (courses versus private repositories) and what that means for my goals.
6. **Navigate fast**: shortcuts to the page, goal or document I need.

## Roles
| Role | Who | Needs |
|---|---|---|
| Visitor / recruiter | Anyone | Fast, readable pages; downloadable PDF; proof for each claim |
| Owner | Roberto | One command to add a course or publish; no manual copy between CSV, S3 and DynamoDB |
| AI assistant | Kiro | Clear rules on sources, profile and what must never be invented ([AGENTS.md](../../AGENTS.md)) |

## Functional requirements
| ID | Requirement | Where |
|---|---|---|
| FR-01 | Generate the resume in English and pt-BR (HTML and PDF) from one data file | `portfolio/config.py`, `resume_html.py`, `resume_latex.py` |
| FR-02 | List all courses and certificates with filters and a link to the proof | `accomplishments.html` |
| FR-03 | Show a dashboard: course hours and charts, active certifications and their expiry, activity correlation (GitHub, university, courses), next goals | `dash.html` |
| FR-04 | Add a course in one command, keeping PDF, S3, CSV and DynamoDB in step; repeatable without duplicates | `add_certificate.py` |
| FR-05 | Group small courses of one platform and topic into one item with a bundle PDF | `group_cover.py` |
| FR-06 | Register next goals and log progress; expose only flagged items | `pdi_goal.py`, `/goals` |
| FR-07 | Publish the course pages and refresh CloudFront in one command | `publish_site.py` |
| FR-08 | Serve courses and goals through a read-only API | `backend/` |
| FR-09 | Build a resume per job description using only documented facts, and list the gaps | `.kiro/steering/job-tailored-resume.md`, `latex/` |
| FR-12 | Filter certifications by status (valid, expiring within 12 months, expired, no expiry), soonest first | `dash.html` (`renderCerts`) |
| FR-13 | Show priority goals first, with progress cards (`priority_goals` in `config.py`) | `dash.html` (`renderSpotlight`) |
| FR-14 | Show the academic performance from the official declaration, without identity documents or the verification code | `portfolio/academic.py`, `data/academic_performance.json` |
| FR-11 | Offer shortcuts (resume PDFs, goals, activity analysis, repository, docs) in one block on the home page | `portfolio/resume_html.py` (`hub_groups`) |
| FR-10 | Track progress on any item and publish charts | `projects/s3-progress-logger/` |

## Non-functional requirements
| ID | Requirement | How it is met |
|---|---|---|
| NFR-01 | Same AWS profile and region everywhere | `s33ding`, `us-east-1`; test `test_add_certificate` asserts the profile |
| NFR-02 | Re-running a load never duplicates a course | `id = uuid5(name\|date)` in `make_accomplishment_id` |
| NFR-03 | No personal documents or secrets in the repository | `.gitignore`, test on the resume data, gitleaks in CI |
| NFR-04 | The public API cannot modify data or leak internals | Lambda policies are read-only; 500 responses carry no detail (tested) |
| NFR-05 | Resume of two pages or less; same years of experience in both languages | Steering rules; test `test_both_resumes_state_the_same_years_of_experience` |
| NFR-06 | Pages show current data within a day | Explicit invalidation on publish; 24 h TTL otherwise |
| NFR-07 | Cost close to zero | On-demand DynamoDB, Lambda free tier, static hosting |

## Business rules
- The CSV keeps the legacy header spelling `plataform`.
- A removed or grouped course is deleted from DynamoDB too; back up first.
- Only items flagged `NextGoal=true` are public; the rest of the PDI stays private.
- The financial-sector client stays unnamed.

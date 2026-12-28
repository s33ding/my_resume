# Data dictionary

## `my_certificates/learning_records/accomplishments.csv`
Header: `name,hours,link,plataform,date,expires,type,hashtag,id_certificate,original_link` (the spelling `plataform`
is legacy and must stay).

| Column | Meaning |
|---|---|
| `name` | Course or certificate title |
| `hours` | Duration, decimal; empty for exams and badges |
| `link` | Public URL of the PDF in `s3://s33ding/accomplishments/`, or a Credly link for badge-only items |
| `plataform` | Provider (KodeKloud, Pluralsight, AWS, ...) |
| `date` | Completion date, `YYYY-MM-DD` |
| `expires` | Expiry date for certifications, else empty |
| `type` | `Course` or `Professional Certification` |
| `hashtag` | Comma separated topics |
| `id_certificate` | Id printed on the certificate |
| `original_link` | Provider's own verification URL |

## DynamoDB `s33ding-accomplishments`
Partition key `id` (string). Same fields as the CSV (empty ones omitted) plus `id`.
`id = uuid5(namespace 5f3c9d2a-7b1e-4e2a-9c6d-0a1b2c3d4e5f, "<name>|<date>")` from `make_accomplishment_id`.
Never invent an id. About 80 items. PAY_PER_REQUEST, defined in `tf/dynamodb.tf`.

## DynamoDB `ProgressTracker`
Partition key `ItemID` (string), sort key `Timestamp` (ISO string, UTC-3, no zone). One row per progress update.

| Attribute | Meaning |
|---|---|
| `ProgressPercentage` | 0 to 100 |
| `NextGoal` | `true` on the first row of an item that is public on the dashboard |
| `Link` | Course URL, optional |

About 190 items. Created by `projects/s3-progress-logger/install.py` (stack `ProgressTrackerStack`).

## DynamoDB `s33ding-iesb-historic`
Partition key `code` (subject code). Attributes: `period` (`1/2021`), `year`, `semester`, `serie`, `name`, `credits`,
`ch`, `grade`, `situacao`. Parsed from the university transcript PDF by `transcript.parse_transcript`. About 55 items.

## S3 objects
| Bucket / key | Content | Public |
|---|---|---|
| `robertomdiniz/` | `styles.css`, `media/fonts/*.woff2`, `media/aws/*.svg`, `index.html`, `index-pt-br.html`, `accomplishments.html`, `dash.html`, `styles.css`, resume PDFs, QR codes, `github-contributions.json` | yes |
| `s33ding/accomplishments/` | certificate PDFs and bundles | yes |
| `s33ding-progress/` | one folder per tracked item, `index.html` | yes |

## `data/academic_performance.json`
Metrics from the official IESB declaration: average, subjects, mention counts (SS, MS, MM, MI, OUTROS, AD), term, issue date.
It holds no identity document, no signatory data and no verification code (the code opens the declaration, so it is given
on request). `portfolio/academic.py` checks that the counts add up and writes the education lines of the resume.

## Expiry of certifications
`expires` in the CSV and the table is empty when the certification does not expire (for example GitHub Foundations, which
Microsoft Learn says needs no renewal). The dashboard derives the status from it: valid, expiring within 12 months,
expired, no expiry. The KCNA date is not confirmed against the issuer yet.

## `data/activity_analysis.json`
Text shown under the Activity Correlation chart: `headline`, `findings[]`, `caveats[]`, `model`, `data_through`, `reviewed`.
Written by the `activity-analysis` skill after every number is checked against the series.

## Personal data (LGPD)
The data is the owner's own and is published on purpose. The GitHub private contributions are stored as monthly
totals only, with no repository names. CPF, RG, CNPJ and home address are not stored in the repository; a test
checks the resume data for CPF and CNPJ patterns. Retention: until the owner removes an item.

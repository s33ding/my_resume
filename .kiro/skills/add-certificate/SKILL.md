---
name: add-certificate
description: Add a new course/certificate PDF to the resume pipeline (rename into my_certificates/, upload to S3, append to accomplishments.csv, upsert into DynamoDB) and publish roberto.levav.it/accomplishments.html and dash.html. All AWS ops use the s33ding profile.
---

# Add Certificate

Add a new certificate/course to the resume accomplishments pipeline.

The user will give a PDF path (and optionally details). Arguments: $ARGUMENTS

## Context & conventions (this repo)

- **AWS profile**: ALWAYS use `s33ding` with region `us-east-1`. Never use the
  default profile. (See `.kiro/steering/aws-conventions.md`.)
- **Local PDFs**: `my_certificates/<platform_slug>_<course name>.pdf`
  - Examples of `platform_slug`: `aws`, `datacamp`, `plural_sight`, `codecademy`,
    `acloudguru`, `udemy`, `kodekloud`, `thm`, `linux_foundation`, `english`.
- **S3**: bucket `s33ding`, prefix `accomplishments/`, uploaded **public-read**
  with `ContentType: application/pdf`.
- **CSV**: `my_certificates/learning_records/accomplishments.csv`
  - Header: `name,hours,link,plataform,date,expires,type,hashtag,id_certificate,original_link`
  - `link` = `https://s33ding.s3.amazonaws.com/accomplishments/<url-encoded filename>.pdf`
  - Note the column is spelled `plataform` (legacy typo — keep it).
- **DynamoDB**: table `s33ding-accomplishments`, hash key `id`.
  - `id` is deterministic: `uuid5(namespace, "<name>|<date>")` via
    `portfolio/courses_db.make_accomplishment_id`, so re-running is idempotent (upsert).

## Steps

Extract the course details first. If the user didn't provide them, read the PDF
text to find the course name and completion date:

```bash
pdftotext "<pdf path>" - | head -40
```

Then run the helper script, which does all four steps (copy → S3 → CSV → DynamoDB):

```bash
cd /home/roberto/Github/my_resume && python3 -m portfolio.add_certificate \
  --pdf "<source pdf>" \
  --name "<Course Name>" \
  --platform "<Platform Name for CSV>" \
  --platform-slug <aws|datacamp|plural_sight|...> \
  --date YYYY-MM-DD \
  --type "Course" \
  --hashtag "TOPIC" \
  [--hours N] [--expires YYYY-MM-DD] \
  [--id-certificate ID] [--original-link URL]
```

For **professional certifications** use `--type "Professional Certification"` and
usually `--expires`. For badge-only certs (Credly etc.) there may be no PDF — in
that case add the CSV row manually with the credly `link` and skip S3.

## Publish (required)

The helper script does NOT regenerate the site. The `PostFileSave` hook only
fires when the CSV is saved in the editor, not when a script writes it. Always run:

```bash
cd /home/roberto/Github/my_resume && python3 -m portfolio.publish_site
```

This rebuilds `accomplishments.html` and `dash.html`, uploads them to the
`robertomdiniz` bucket, and invalidates CloudFront for `roberto.levav.it` and
`me.levav.it`. It needs `PyPDF2` (`pip install -r requirements.txt`).

If the course was a "Next goal" (see the `next-goals` skill), also log it at 100%
so the dash shows it as Completed:

```bash
python3 -m portfolio.pdi_goal progress "<ItemID exactly as in list --goals>" 100
```

## Verify

Confirm all four targets, using the `s33ding` profile:

```bash
# local file
ls -la "my_certificates/<platform_slug>_<name>.pdf"
# S3 object is public (expect 200 application/pdf)
curl -s -o /dev/null -w "%{http_code} %{content_type}\n" "<link from CSV>"
# CSV row present
grep -i "<name>" my_certificates/learning_records/accomplishments.csv
# DynamoDB item present
aws dynamodb scan --table-name s33ding-accomplishments \
  --filter-expression "contains(#n, :v)" \
  --expression-attribute-names '{"#n":"name"}' \
  --expression-attribute-values '{":v":{"S":"<name fragment>"}}' \
  --profile s33ding --region us-east-1

# live pages (allow ~30s for CloudFront); expect 1 on each
for u in accomplishments dash; do
  curl -s "https://roberto.levav.it/$u.html?x=$RANDOM" | grep -c "<name fragment>"
done
```

# AWS Conventions

## Profile

All AWS operations in this project MUST use the `s33ding` AWS profile.

- Never use the `default` profile or rely on ambient credentials.
- Region is always `us-east-1`.

### CLI

```bash
aws <service> <command> --profile s33ding --region us-east-1
```

### boto3

```python
import boto3

session = boto3.Session(profile_name="s33ding")
client = session.client("<service>", region_name="us-east-1")
```

### AWS SAM

`sam deploy` / `sam sync` must target the `s33ding` profile. This is pinned in
`backend/samconfig.toml`:

```toml
[default.deploy.parameters]
region = "us-east-1"
profile = "s33ding"
```

For ad-hoc SAM commands, pass it explicitly:

```bash
sam deploy --profile s33ding --region us-east-1
```

### Terraform

The provider is pinned to the same profile/region in `tf/provider.tf`:

```hcl
provider "aws" {
  region  = "us-east-1"
  profile = "s33ding"
}
```

## Resources

- S3 bucket: `s33ding` (certificate PDFs live under `accomplishments/`, public-read)
- S3 bucket: `robertomdiniz` (static website)
- DynamoDB table: `s33ding-accomplishments` (courses/certifications)
- DynamoDB table: `ProgressTracker` (PDI progress, owned by `projects/s3-progress-logger`).
  Only items flagged `NextGoal=true` are shown on `dash.html` ("Next goals"); never
  publish the rest of the PDI. Use the `/next-goals` skill to add goals or log progress.

## Adding a certificate

Use the `/add-certificate` skill (`.kiro/skills/add-certificate/SKILL.md`) to add
a new course/certificate. It renames the PDF into `my_certificates/`, uploads it
to `s3://s33ding/accomplishments/` (public-read), appends a row to
`my_certificates/learning_records/accomplishments.csv`, and upserts the item into
the `s33ding-accomplishments` DynamoDB table.

The skill and its helper (`portfolio/add_certificate.py`) MUST use the
`s33ding` profile for every AWS call — both the S3 upload and the DynamoDB
upsert. Do not fall back to the default profile or ambient credentials.

## Always keep the CSV updated

Whenever a new course or certificate is added, `accomplishments.csv`
(`my_certificates/learning_records/accomplishments.csv`) MUST be updated — never
skip it. This applies even to badge-only certs with no PDF (add the row manually
with the Credly `link`, skip the S3 step).

Keep the CSV, S3, and the `s33ding-accomplishments` DynamoDB table in sync. Do
not edit the CSV in isolation: when a row is added or changed, the matching S3
object and DynamoDB item must move with it (the `/add-certificate` skill does all
of this in one run and is idempotent). Preserve the legacy header spelling
`plataform`.

## DynamoDB is the source of truth for courses

Every change to the courses/certificates MUST be written to the
`s33ding-accomplishments` table (profile `s33ding`, `us-east-1`), not only to
the CSV or the local files. This covers adding, editing, grouping and removing.

- **Add**: use `/add-certificate` (it upserts the item).
- **Edit** (hours, links, hashtags): `update_item` on the existing `id`, and
  change the same row in the CSV.
- **Remove or group**: `delete_item` for each replaced course and add one item
  for the group. Back up the CSV and a table scan to `/tmp/bak/` first.
- **ids**: always `make_accomplishment_id(name, date)` from
  `portfolio/courses_db.py`. Never invent ids.
- **Grouped courses**: small courses of the same platform and topic (for example
  four 0.3 hr SageMaker courses) are ONE item named `<Topic> (N courses)`, with
  summed hours and the date of the latest course. The link points to a bundle PDF
  built by `portfolio/group_cover.py` (Pluralsight-style cover plus the
  certificates). Do not leave the individual courses in the table.
- **Verify** after each change: scan the table (`--select COUNT` or a filter on
  `name`) and confirm the item exists or is gone.

## Publishing the course pages

The site page `site/accomplishments.html` is static, so a change in DynamoDB or
the CSV does not show on the site until the page is regenerated and uploaded.
After any course change:

Run `python3 -m portfolio.publish_site`. It regenerates `site/accomplishments.html`
and `site/dash.html` from the CSV and uploads both to the `robertomdiniz` bucket
(`s33ding` profile). Then check that the live page contains the new course:
`curl -s https://roberto.levav.it/dash.html | grep -c "<course name>"`.

The hook `.kiro/hooks/publish-accomplishments.json` runs this automatically when
`accomplishments.csv` is saved in the editor. Changes made by a script (for
example `add_certificate.py` or a Python CSV rewrite) do not trigger it, so run
`publish_site.py` yourself at the end of those. The published site is
`https://roberto.levav.it` (CloudFront `E1NVC0NOL5UQX4`); always use this domain
in links and "Published at" footers. `me.levav.it` (`E1XVPIK51EHMAD`) serves the
same bucket. Both have a 24 h default TTL, so
edges keep old pages for up to a day. `publish_site.py` invalidates `/accomplishments.html` and
`/dash.html` on both distributions after uploading; never upload these pages without invalidating.

Do not run the full `main.py` just for this: it also rebuilds the resumes and
syncs all of `my_certificates/` to S3.

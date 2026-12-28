# 0001: Static site on S3 and CloudFront, regenerated from local data

- Status: Accepted (2026-12)
- Area: hosting

## Context
The site has three pages that change only when the owner adds a course or edits the resume. A server or a database
behind it would cost money and need patching.

## Decision
Generate HTML and PDFs locally (`main.py`, `publish_site.py`), upload to S3 `robertomdiniz`, serve through CloudFront
(`roberto.levav.it`, `me.levav.it`). Live data (next goals, GitHub activity) is fetched by the browser from a small API
and a JSON file.

## Consequences
- Near-zero cost, nothing to patch, easy rollback with git.
- A data change is invisible until the pages are regenerated and CloudFront is invalidated; `publish_site.py` does both.
- The buckets are public, so nothing private may be stored there.

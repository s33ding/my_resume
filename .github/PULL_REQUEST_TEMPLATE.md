## What and why
<!-- One or two sentences. Link the issue: Closes #123 -->

## How it was tested
<!-- Commands run. Paste the relevant output. -->
- [ ] `ruff check .` and `python -m pytest --cov` pass
- [ ] If the site changed: ran `python3 -m portfolio.publish_site` and checked the live page (or: not applicable because ...)

## Risk and rollback
<!-- What can break (published pages, DynamoDB, S3, Lambda). How to undo it: revert, backup in /tmp/bak, sam deploy of the previous commit. -->

## Checklist
- [ ] No secrets, keys, tokens or personal documents (CPF, RG, CNPJ, home address) in the diff
- [ ] The CSV, S3 and DynamoDB moved together if a course changed
- [ ] Docs updated: README / AGENTS.md / docs/ for changed commands or paths
- [ ] CHANGELOG.md has a line under "Unreleased"
- [ ] IAM, bucket policy or public-access changes are called out above

"""Regenerate and upload only the course pages (accomplishments and dashboard).

Run after any change to accomplishments.csv or the DynamoDB table:
``python3 -m portfolio.publish_site``. It does NOT rebuild the resumes or sync
my_certificates/ (that is ``python3 -m portfolio.build``).
Uses the s33ding profile through portfolio.s3.
"""

import sys
import time

import boto3

from portfolio import config
from portfolio.github_private import load_private_monthly
from portfolio.pdi import load_pdi_monthly
from portfolio.s3 import upload_file_to_s3, upload_site_assets
from portfolio.site_pages import accomplishments_html, dash_html
from portfolio.transcript import load_transcript_from_dynamodb

# Both serve the robertomdiniz bucket, default TTL 24h.
# roberto.levav.it is the published site.
DISTRIBUTION_IDS = {
    "me.levav.it": "E1XVPIK51EHMAD",
    "roberto.levav.it": "E1NVC0NOL5UQX4",
}


def invalidate(paths):
    """Ask both CloudFront distributions to drop the cached ``paths``."""
    cloudfront = boto3.Session(profile_name="s33ding").client(
        "cloudfront", region_name="us-east-1"
    )
    for domain, dist_id in DISTRIBUTION_IDS.items():
        response = cloudfront.create_invalidation(
            DistributionId=dist_id,
            InvalidationBatch={
                "Paths": {"Quantity": len(paths), "Items": paths},
                "CallerReference": f"publish-{dist_id}-{time.time()}",
            },
        )
        invalidation_id = response["Invalidation"]["Id"]
        print(f"CloudFront invalidation {invalidation_id} ({domain}) for {paths}")


def main():
    accomplishments_html(
        data=config.accomplishments_csv, output_file=config.accomplishments_html
    )
    dash_html(
        data=config.accomplishments_csv,
        output_file=config.dash_html,
        transcript=load_transcript_from_dynamodb(),
        pdi_monthly=load_pdi_monthly(),
        gh_private_monthly=load_private_monthly(),
        goals_api_url=config.goals_api_url,
        priority_goals=config.priority_goals,
    )
    pages = [
        (config.accomplishments_html, config.path_accomplishments_html),
        (config.dash_html, config.path_dash_html),
    ]
    if not upload_site_assets(str(config.ROOT / "site"), config.bucket_name):
        sys.exit("upload failed: site assets (styles, fonts, icons)")
    for local, key in pages:
        if not upload_file_to_s3(local, config.bucket_name, key):
            sys.exit(f"upload failed: {key}")
    invalidate(
        [
            "/" + config.path_accomplishments_html,
            "/" + config.path_dash_html,
            "/styles.css",
        ]
    )
    print("Published accomplishments.html, dash.html and the design assets")


if __name__ == "__main__":
    main()

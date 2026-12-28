#!/usr/bin/env python3
"""
Add a certificate/course to the resume pipeline in one shot.

Does all of the following (idempotently):
  1. Copies/renames the source PDF into my_certificates/ as "<platform>_<name>.pdf"
  2. Uploads it to s3://s33ding/accomplishments/ (public-read, application/pdf)
  3. Appends a row to my_certificates/learning_records/accomplishments.csv
  4. Upserts the item into the s33ding-accomplishments DynamoDB table

ALL AWS operations use the `s33ding` profile (see .kiro/steering/aws-conventions.md).

Usage:
  python3 -m portfolio.add_certificate \
      --pdf ~/Downloads/kiro-course.pdf \
      --name "Kiro: From Basics to Advanced Features" \
      --platform "Amazon Web Services Training and Certification" \
      --platform-slug aws \
      --date 2026-11-02 \
      --type Course \
      --hashtag "AI, AWS" \
      [--hours 1.5] [--expires 2028-01-01] \
      [--id-certificate ABC123] [--original-link https://...]
"""

import argparse
import csv
import os
import shutil
import urllib.parse

import boto3

from portfolio.courses_db import make_accomplishment_id
from portfolio.paths import ROOT

# --- Project constants -------------------------------------------------------
PROFILE = "s33ding"
REGION = "us-east-1"
BUCKET = "s33ding"
S3_PREFIX = "accomplishments"
TABLE = "s33ding-accomplishments"

CERTS_DIR = os.path.join(ROOT, "my_certificates")
CSV_PATH = os.path.join(CERTS_DIR, "learning_records", "accomplishments.csv")
CSV_FIELDS = [
    "name",
    "hours",
    "link",
    "plataform",
    "date",
    "expires",
    "type",
    "hashtag",
    "id_certificate",
    "original_link",
]


def build_local_filename(platform_slug, name):
    """<platform>_<course name>.pdf  (matches existing convention).

    Keeps spaces but strips characters that are awkward in filenames / S3 keys
    (colons, slashes). The full, unmodified name is still used in the CSV and
    DynamoDB.
    """
    safe_name = name.replace("/", "-").replace(":", "").strip()
    return f"{platform_slug}_{safe_name}.pdf"


def build_s3_link(object_key):
    """Public URL exactly as stored in the CSV link column."""
    quoted = urllib.parse.quote(object_key)
    return f"https://{BUCKET}.s3.amazonaws.com/{quoted}"


def copy_pdf(src_pdf, local_filename):
    dst = os.path.join(CERTS_DIR, local_filename)
    shutil.copy2(os.path.expanduser(src_pdf), dst)
    print(f"[1/4] Copied PDF -> {dst}")
    return dst


def upload_to_s3(local_path, object_key):
    session = boto3.Session(profile_name=PROFILE)
    s3 = session.client("s3", region_name=REGION)
    s3.upload_file(
        local_path,
        BUCKET,
        object_key,
        ExtraArgs={"ACL": "public-read", "ContentType": "application/pdf"},
    )
    link = build_s3_link(object_key)
    print(f"[2/4] Uploaded -> s3://{BUCKET}/{object_key} ({link})")
    return link


def csv_has_course(name, date):
    """True when the CSV already holds a row with this name and date.

    Name and date are what the DynamoDB id is made of, so the same pair is the
    same course.
    """
    if not os.path.exists(CSV_PATH):
        return False
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        return any(
            record["name"].strip() == name.strip()
            and record["date"].strip() == date.strip()
            for record in csv.DictReader(handle)
        )


def append_csv_row(row):
    """Append ``row`` unless the course is already there. Return True if added.

    Running the same command twice must not duplicate the course. To change a
    row that exists, edit it in the CSV and in DynamoDB (see the runbook).
    """
    if not row.get("name"):
        raise ValueError("name is required")
    if csv_has_course(row["name"], row.get("date", "")):
        print(f"[3/4] CSV already has this course, left unchanged -> {CSV_PATH}")
        return False
    # ensure trailing newline before appending
    if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0:
        with open(CSV_PATH, "rb") as f:
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                with open(CSV_PATH, "a", encoding="utf-8") as fa:
                    fa.write("\n")
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writerow({k: row.get(k, "") for k in CSV_FIELDS})
    print(f"[3/4] Appended CSV row -> {CSV_PATH}")
    return True


def upsert_dynamodb(row):
    item = {
        "id": make_accomplishment_id(row["name"], row.get("date", "")),
        "name": row["name"],
        "hours": row.get("hours", ""),
        "link": row.get("link", ""),
        "plataform": row.get("plataform", ""),
        "date": row.get("date", ""),
        "expires": row.get("expires", ""),
        "type": row.get("type", ""),
        "hashtag": row.get("hashtag", ""),
        "id_certificate": row.get("id_certificate", ""),
        "original_link": row.get("original_link", ""),
    }
    item = {k: v for k, v in item.items() if v != ""}
    session = boto3.Session(profile_name=PROFILE)
    table = session.resource("dynamodb", region_name=REGION).Table(TABLE)
    table.put_item(Item=item)
    print(f"[4/4] Upserted DynamoDB item -> id={item['id']}")
    return item["id"]


def main():
    p = argparse.ArgumentParser(description="Add a certificate to the resume pipeline.")
    p.add_argument("--pdf", required=True, help="Path to source PDF")
    p.add_argument("--name", required=True, help="Course/certification name")
    p.add_argument(
        "--platform", required=True, help="Platform name (CSV 'plataform' column)"
    )
    p.add_argument(
        "--platform-slug",
        required=True,
        help="Filename prefix, e.g. aws, datacamp, plural_sight",
    )
    p.add_argument("--date", required=True, help="Completion date YYYY-MM-DD")
    p.add_argument(
        "--type", default="Course", help="Course | Professional Certification"
    )
    p.add_argument("--hashtag", default="", help="Topic tag(s), e.g. 'AI, AWS'")
    p.add_argument("--hours", default="", help="Course hours")
    p.add_argument("--expires", default="", help="Expiry date YYYY-MM-DD")
    p.add_argument("--id-certificate", default="", dest="id_certificate")
    p.add_argument("--original-link", default="", dest="original_link")
    args = p.parse_args()

    local_filename = build_local_filename(args.platform_slug, args.name)
    object_key = f"{S3_PREFIX}/{local_filename}"

    local_path = copy_pdf(args.pdf, local_filename)
    link = upload_to_s3(local_path, object_key)

    row = {
        "name": args.name,
        "hours": args.hours,
        "link": link,
        "plataform": args.platform,
        "date": args.date,
        "expires": args.expires,
        "type": args.type,
        "hashtag": args.hashtag,
        "id_certificate": args.id_certificate,
        "original_link": args.original_link,
    }
    append_csv_row(row)
    upsert_dynamodb(row)
    print("\nDone. Certificate added across local, S3, CSV, and DynamoDB.")


if __name__ == "__main__":
    main()

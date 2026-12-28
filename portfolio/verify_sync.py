"""Check that the CSV and the DynamoDB table describe the same courses.

Read only. Compares the ids the CSV rows produce (``make_accomplishment_id``)
with the items in ``s33ding-accomplishments`` and reports courses that are
missing on either side or whose fields differ. Exit code 1 means drift.

Run with ``python3 -m portfolio.verify_sync``.
"""

import csv
import sys

import boto3

from portfolio.add_certificate import PROFILE, REGION, TABLE
from portfolio.courses_db import clean_value, make_accomplishment_id
from portfolio.paths import CSV_PATH

COMPARED_FIELDS = (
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
)


def normalise(course):
    """Compare hours as numbers: "2" in the CSV and "2.0" in DynamoDB are equal."""
    course = dict(course)
    if "hours" in course:
        try:
            course["hours"] = f"{float(course['hours']):g}"
        except ValueError:
            pass
    return course


def read_csv_courses(path=CSV_PATH):
    """Return {id: {field: value}} for every CSV row, empty values removed."""
    courses = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            name = clean_value(row.get("name"))
            if not name:
                continue
            date = clean_value(row.get("date"))
            course = {f: clean_value(row.get(f)) for f in COMPARED_FIELDS}
            courses[make_accomplishment_id(name, date)] = {
                k: v for k, v in course.items() if v
            }
    return courses


def read_table_courses():
    """Return {id: {field: value}} for every item in the table."""
    session = boto3.Session(profile_name=PROFILE)
    table = session.resource("dynamodb", region_name=REGION).Table(TABLE)
    items, kwargs = [], {}
    while True:
        page = table.scan(**kwargs)
        items += page["Items"]
        if "LastEvaluatedKey" not in page:
            break
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]
    return {
        item["id"]: {f: str(item[f]).strip() for f in COMPARED_FIELDS if f in item}
        for item in items
    }


def compare(csv_courses, table_courses):
    """Return (only_csv, only_table, different) as sorted lists of ids/diffs."""
    only_csv = sorted(set(csv_courses) - set(table_courses))
    only_table = sorted(set(table_courses) - set(csv_courses))
    different = []
    for course_id in sorted(set(csv_courses) & set(table_courses)):
        left = normalise(csv_courses[course_id])
        right = normalise(table_courses[course_id])
        fields = [f for f in COMPARED_FIELDS if left.get(f) != right.get(f)]
        if fields:
            different.append((course_id, fields))
    return only_csv, only_table, different


def main():
    csv_courses = read_csv_courses()
    table_courses = read_table_courses()
    only_csv, only_table, different = compare(csv_courses, table_courses)
    print(f"CSV: {len(csv_courses)} courses, DynamoDB: {len(table_courses)} items")
    for course_id in only_csv:
        print(f"only in CSV: {csv_courses[course_id].get('name')} ({course_id})")
    for course_id in only_table:
        print(f"only in DynamoDB: {table_courses[course_id].get('name')} ({course_id})")
    for course_id, fields in different:
        name = csv_courses[course_id].get("name")
        print(f"different: {name} ({course_id}) fields: {', '.join(fields)}")
    if only_csv or only_table or different:
        sys.exit(1)
    print("in sync")


if __name__ == "__main__":
    main()

import uuid

import boto3
import pandas as pd

# Stable namespace so the same course always maps to the same id (idempotent loads)
ACCOMPLISHMENTS_NAMESPACE = uuid.UUID("5f3c9d2a-7b1e-4e2a-9c6d-0a1b2c3d4e5f")


def make_accomplishment_id(name, date):
    """Deterministic id from course name + date so re-running the migration upserts."""
    key = f"{str(name).strip()}|{str(date).strip()}"
    return str(uuid.uuid5(ACCOMPLISHMENTS_NAMESPACE, key))


def clean_value(value):
    """Normalize pandas/NaN values into DynamoDB-friendly strings."""
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    s = str(value).strip()
    return "" if s.lower() == "nan" else s


def migrate_csv_to_dynamodb(
    csv_path, table_name, profile_name="s33ding", region="us-east-1"
):
    """
    Loads every row of the accomplishments CSV into the DynamoDB table.
    Uses a deterministic id (name + date) so the operation is idempotent.
    """
    session = boto3.Session(profile_name=profile_name)
    table = session.resource("dynamodb", region_name=region).Table(table_name)

    df = pd.read_csv(csv_path)

    written = 0
    with table.batch_writer() as batch:
        for _, row in df.iterrows():
            name = clean_value(row.get("name"))
            date = clean_value(row.get("date"))
            if not name:
                continue

            item = {
                "id": make_accomplishment_id(name, date),
                "name": name,
                "hours": clean_value(row.get("hours")),
                "link": clean_value(row.get("link")),
                "plataform": clean_value(row.get("plataform")),
                "date": date,
                "expires": clean_value(row.get("expires")),
                "type": clean_value(row.get("type")),
                "hashtag": clean_value(row.get("hashtag")),
                "id_certificate": clean_value(row.get("id_certificate")),
                "original_link": clean_value(row.get("original_link")),
            }
            # Drop empty attributes to keep items lean
            item = {k: v for k, v in item.items() if v != ""}
            batch.put_item(Item=item)
            written += 1

    print(f"Migrated {written} accomplishments to s3://dynamodb table '{table_name}'")
    return written

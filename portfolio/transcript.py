"""
Parse the IESB academic transcript (histórico) PDF and migrate it to DynamoDB.

Table: s33ding-iesb-historic
Partition key: code  (e.g. "CIA004" — unique per subject)

Each item stores: period, year, semester, serie, code, name, credits, ch,
grade (conceito), situacao (Aprovado/Dispensado/Matriculado/Reprovado).
"""

import re

import boto3

try:
    from pypdf import PdfReader
except ImportError:  # fallback for older envs
    from PyPDF2 import PdfReader


_PERIOD_LINE = re.compile(r"^\d{1,2}/\d{4}\s")

_ROW = re.compile(
    r"^(?P<period>\d{1,2}/\d{4})\s+(?P<serie>\d+)(?P<code>[A-Z]+\d+)\s*-\s*"
    r"(?P<name>.+?)\s*"
    r"(?P<cred>\d+\.\d{2})\s+(?P<ch>\d+\.\d{2})\s+(?P<grade>[A-Z]{2})\s+"
    r"(?P<situacao>Aprovado|Dispensado|Reprovado)"
)
_ROW_ENROLLED = re.compile(
    r"^(?P<period>\d{1,2}/\d{4})\s+(?P<serie>\d+)(?P<code>[A-Z]+\d+)\s*-\s*"
    r"(?P<name>.+?)\s*(?P<cred>\d+\.\d{2})\s+(?P<situacao>Matriculado)"
)


def parse_transcript(pdf_path):
    """Return a list of subject dicts parsed from the transcript PDF."""
    reader = PdfReader(pdf_path)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

    # Rejoin subject names that wrap across lines: a new record always starts
    # with a period token like "1/2021 ".
    records, buf = [], ""
    for line in text.split("\n"):
        if _PERIOD_LINE.match(line):
            if buf:
                records.append(buf)
            buf = line
        elif buf:
            buf += " " + line.strip()
    if buf:
        records.append(buf)

    subjects = []
    for rec in records:
        rec = re.sub(r"\s+", " ", rec).strip()
        m = _ROW.match(rec) or _ROW_ENROLLED.match(rec)
        if not m:
            continue
        d = m.groupdict()
        sem, year = d["period"].split("/")
        subjects.append(
            {
                "code": d["code"],
                "period": d["period"],
                "year": int(year),
                "semester": int(sem),
                "serie": int(d["serie"]),
                "name": d["name"].strip(),
                "credits": d["cred"],
                "ch": d.get("ch", "") or "",
                "grade": d.get("grade", "") or "",
                "situacao": d["situacao"],
            }
        )
    return subjects


def migrate_transcript_to_dynamodb(
    pdf_path,
    table_name="s33ding-iesb-historic",
    profile_name="s33ding",
    region="us-east-1",
):
    """Parse the transcript and upsert every subject into DynamoDB."""
    subjects = parse_transcript(pdf_path)
    session = boto3.Session(profile_name=profile_name)
    table = session.resource("dynamodb", region_name=region).Table(table_name)

    written = 0
    with table.batch_writer() as batch:
        for s in subjects:
            item = {k: v for k, v in s.items() if v != ""}
            batch.put_item(Item=item)
            written += 1

    print(f"Migrated {written} subjects to DynamoDB table '{table_name}'")
    return written, subjects


def load_transcript_from_dynamodb(
    table_name="s33ding-iesb-historic", profile_name="s33ding", region="us-east-1"
):
    """Load all transcript subjects from DynamoDB. Returns [] on any error."""
    try:
        session = boto3.Session(profile_name=profile_name)
        table = session.resource("dynamodb", region_name=region).Table(table_name)
        items, kwargs = [], {}
        while True:
            resp = table.scan(**kwargs)
            items.extend(resp.get("Items", []))
            if "LastEvaluatedKey" not in resp:
                break
            kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]
        return items
    except Exception as exc:  # noqa: BLE001
        print(f"Could not load transcript from DynamoDB: {exc}")
        return []

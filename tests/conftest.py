"""Shared test setup.

Tests never touch AWS, the network or the real CSV: AWS is replaced by fakes.
"""

import importlib.util
import os
import sys
from unittest import mock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# boto3 reads ~/.aws when a profile is named; a test must never pick up real
# credentials.
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
os.environ["AWS_CONFIG_FILE"] = os.devnull
os.environ["AWS_SHARED_CREDENTIALS_FILE"] = os.devnull


class FakeTable:
    """In-memory stand-in for a boto3 DynamoDB Table.

    Supports scan, get_item, put_item and query.
    """

    def __init__(self, items=None, key="id"):
        self.items = list(items or [])
        self.key = key
        self.scan_pages = None  # optional list of pages to exercise pagination

    def scan(self, **kwargs):
        if self.scan_pages is not None:
            start = kwargs.get("ExclusiveStartKey", {}).get("page", 0)
            page = {"Items": self.scan_pages[start]}
            if start + 1 < len(self.scan_pages):
                page["LastEvaluatedKey"] = {"page": start + 1}
            return page
        return {"Items": list(self.items)}

    def get_item(self, Key):
        for it in self.items:
            if all(it.get(k) == v for k, v in Key.items()):
                return {"Item": it}
        return {}

    def put_item(self, Item):
        self.items.append(Item)

    def query(self, KeyConditionExpression=None, Limit=None, **_):
        # Tests pass Key("ItemID").eq(x); read the value back from the expression.
        wanted = KeyConditionExpression._values[1]
        found = [i for i in self.items if i.get("ItemID") == wanted]
        return {"Items": found[:Limit] if Limit else found}


@pytest.fixture
def fake_table():
    return FakeTable


def load_lambda(name, table):
    """Import backend/src/<name>/app.py with boto3 replaced, and return the module."""
    path = os.path.join(ROOT, "backend", "src", name, "app.py")
    spec = importlib.util.spec_from_file_location(f"lambda_{name}", path)
    module = importlib.util.module_from_spec(spec)
    with mock.patch("boto3.resource") as res:
        res.return_value.Table.return_value = table
        spec.loader.exec_module(module)
    module._table = table
    return module


@pytest.fixture
def load_lambda_module():
    return load_lambda


@pytest.fixture
def sample_csv(tmp_path):
    """Small accomplishments CSV: real header, a blank-hours row, a row w/o link."""
    path = tmp_path / "accomplishments.csv"
    header = "name,hours,link,plataform,date,expires,type,hashtag,id_certificate"
    pdf = "https://s33ding.s3.amazonaws.com"
    rows = [
        header + ",original_link",
        f"Old course,2.5,{pdf}/a.pdf,KodeKloud,2023-05-01,,Course,KAFKA,,",
        f"New exam,,{pdf}/b.pdf,AWS,2025-11-20,2028-11-20,"
        "Professional Certification,AWS,X1,",
        "No link,1,,Pluralsight,2024-01-10,,Course,,,",
    ]
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return str(path)

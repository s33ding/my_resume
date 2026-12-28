import csv

import pytest

from portfolio import add_certificate as ac


def test_local_filename_strips_awkward_characters():
    assert (
        ac.build_local_filename("aws", "Kiro: Basics/Advanced")
        == "aws_Kiro Basics-Advanced.pdf"
    )


def test_s3_link_is_url_quoted_and_public():
    link = ac.build_s3_link("accomplishments/aws_Kiro Basics.pdf")
    assert (
        link == "https://s33ding.s3.amazonaws.com/accomplishments/aws_Kiro%20Basics.pdf"
    )


def test_csv_fields_keep_the_legacy_plataform_spelling():
    assert "plataform" in ac.CSV_FIELDS
    assert "platform" not in ac.CSV_FIELDS


def test_append_csv_row_requires_a_name():
    with pytest.raises(ValueError):
        ac.append_csv_row({"name": ""})


def test_append_csv_row_adds_missing_newline_and_follows_field_order(
    tmp_path, monkeypatch
):
    path = tmp_path / "accomplishments.csv"
    path.write_text(
        ",".join(ac.CSV_FIELDS) + "\nold,1,,,2020-01-01,,Course,,,", encoding="utf-8"
    )  # no trailing newline
    monkeypatch.setattr(ac, "CSV_PATH", str(path))
    ac.append_csv_row({"name": "New course", "plataform": "AWS", "date": "2026-01-02"})
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert [r["name"] for r in rows] == ["old", "New course"]
    assert rows[1]["plataform"] == "AWS"


class _Table:
    def __init__(self):
        self.put = None

    def put_item(self, Item):
        self.put = Item


def _patch_dynamo(monkeypatch, table):
    class Session:
        def __init__(self, profile_name):
            assert (
                profile_name == "s33ding"
            )  # aws-conventions: always the s33ding profile

        def resource(self, service, region_name):
            assert (service, region_name) == ("dynamodb", "us-east-1")
            return type(
                "R",
                (),
                {
                    "Table": lambda self, name: (
                        (_ for _ in ()).throw(AssertionError)
                        if name != ac.TABLE
                        else table
                    )
                },
            )()

    monkeypatch.setattr(ac.boto3, "Session", Session)


def test_upsert_uses_the_deterministic_id_and_drops_empty_fields(monkeypatch):
    table = _Table()
    _patch_dynamo(monkeypatch, table)
    row = {
        "name": "Kafka",
        "date": "2025-12-07",
        "plataform": "KodeKloud",
        "hours": "",
        "link": "https://x",
    }
    item_id = ac.upsert_dynamodb(row)
    assert item_id == ac.make_accomplishment_id("Kafka", "2025-12-07")
    assert table.put["id"] == item_id
    assert "hours" not in table.put and "expires" not in table.put
    assert table.put["plataform"] == "KodeKloud"


def test_rerunning_the_same_course_does_not_duplicate_the_csv_row(
    tmp_path, monkeypatch
):
    path = tmp_path / "accomplishments.csv"
    path.write_text(",".join(ac.CSV_FIELDS) + "\n", encoding="utf-8")
    monkeypatch.setattr(ac, "CSV_PATH", str(path))
    row = {"name": "Kafka", "plataform": "KodeKloud", "date": "2025-12-07"}
    assert ac.append_csv_row(row) is True
    assert ac.append_csv_row(dict(row, hours="9")) is False  # same name and date
    assert ac.append_csv_row(dict(row, date="2025-12-08")) is True  # another date
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert [(r["name"], r["date"], r["hours"]) for r in rows] == [
        ("Kafka", "2025-12-07", ""),
        ("Kafka", "2025-12-08", ""),
    ]

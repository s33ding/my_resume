import json
from decimal import Decimal


def _body(resp):
    return json.loads(resp["body"])


def test_accomplishments_list_is_sorted_newest_first_and_paginated(
    fake_table, load_lambda_module
):
    table = fake_table()
    table.scan_pages = [
        [{"id": "a", "date": "2024-01-01"}],
        [{"id": "b", "date": "2025-06-01", "hours": Decimal("1.5")}, {"id": "c"}],
    ]
    app = load_lambda_module("accomplishments", table)
    resp = app.lambda_handler({}, None)
    assert resp["statusCode"] == 200
    assert [i["id"] for i in _body(resp)["items"]] == ["b", "a", "c"]
    assert _body(resp)["count"] == 3
    assert _body(resp)["items"][0]["hours"] == 1.5  # Decimal is serialised as a number


def test_accomplishments_get_one_and_not_found(fake_table, load_lambda_module):
    app = load_lambda_module("accomplishments", fake_table([{"id": "a", "name": "X"}]))
    assert (
        app.lambda_handler({"pathParameters": {"id": "a"}}, None)["statusCode"] == 200
    )
    assert (
        app.lambda_handler({"pathParameters": {"id": "zzz"}}, None)["statusCode"] == 404
    )


def test_accomplishments_error_does_not_leak_details(fake_table, load_lambda_module):
    table = fake_table()
    table.scan = lambda **kw: (_ for _ in ()).throw(RuntimeError("secret table arn"))
    resp = load_lambda_module("accomplishments", table).lambda_handler({}, None)
    assert resp["statusCode"] == 500
    assert "secret" not in resp["body"]


def test_goals_returns_only_next_goal_items_with_history(
    fake_table, load_lambda_module
):
    table = fake_table(
        [
            {
                "ItemID": "Course A",
                "Timestamp": "2026-01-01T10:00:00.123",
                "ProgressPercentage": 0,
                "NextGoal": True,
                "Link": "https://a",
            },
            {
                "ItemID": "Course A",
                "Timestamp": "2026-02-01T10:00:00",
                "ProgressPercentage": 40,
            },
            {
                "ItemID": "Private PDI item",
                "Timestamp": "2026-02-01T10:00:00",
                "ProgressPercentage": 90,
            },
        ]
    )
    app = load_lambda_module("goals", table)
    body = _body(app.lambda_handler({}, None))
    assert body["count"] == 1
    goal = body["items"][0]
    assert (
        goal["name"] == "Course A"
        and goal["progress"] == 40
        and goal["updated"] == "2026-02-01"
    )
    assert goal["link"] == "https://a"
    assert goal["history"] == [["2026-01-01T10:00:00", 0], ["2026-02-01T10:00:00", 40]]
    assert "Private PDI item" not in json.dumps(body)


def test_goals_error_is_a_generic_500(fake_table, load_lambda_module):
    table = fake_table()
    table.scan = lambda **kw: (_ for _ in ()).throw(RuntimeError("boom"))
    resp = load_lambda_module("goals", table).lambda_handler({}, None)
    assert resp["statusCode"] == 500 and "boom" not in resp["body"]

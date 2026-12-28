from portfolio import courses_db as df


class _Batch:
    def __init__(self, sink):
        self.sink = sink

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def put_item(self, Item):
        self.sink.append(Item)


def test_migration_loads_every_row_with_deterministic_ids_and_no_empty_attributes(
    sample_csv, monkeypatch
):
    items = []
    table = type("T", (), {"batch_writer": lambda self: _Batch(items)})()

    class Session:
        def __init__(self, profile_name):
            assert profile_name == "s33ding"

        def resource(self, service, region_name):
            return type("R", (), {"Table": lambda self, name: table})()

    monkeypatch.setattr(df.boto3, "Session", Session)
    assert df.migrate_csv_to_dynamodb(sample_csv, "s33ding-accomplishments") == 3
    by_name = {i["name"]: i for i in items}
    assert by_name["Old course"]["id"] == df.make_accomplishment_id(
        "Old course", "2023-05-01"
    )
    assert "hours" not in by_name["New exam"] and "expires" not in by_name["Old course"]
    assert by_name["New exam"]["expires"] == "2028-11-20"

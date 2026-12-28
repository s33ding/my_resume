from portfolio import pdi


def _patch_session(monkeypatch, table):
    class Session:
        def __init__(self, profile_name):
            assert profile_name == "s33ding"

        def resource(self, service, region_name):
            return type("R", (), {"Table": lambda self, name: table})()

    monkeypatch.setattr(pdi.boto3, "Session", Session)


def test_monthly_counts_updates_per_month_across_pages(fake_table, monkeypatch):
    table = fake_table()
    table.scan_pages = [
        [{"Timestamp": "2026-01-05T10:00:00"}, {"Timestamp": "2026-01-20T10:00:00"}],
        [{"Timestamp": "2026-02-01T10:00:00"}, {"Timestamp": "garbage"}],
    ]
    _patch_session(monkeypatch, table)
    assert pdi.load_pdi_monthly() == {"2026-01": 2, "2026-02": 1}


def test_monthly_returns_empty_dict_on_error(monkeypatch):
    monkeypatch.setattr(
        pdi.boto3,
        "Session",
        lambda **kw: (_ for _ in ()).throw(RuntimeError("no profile")),
    )
    assert pdi.load_pdi_monthly() == {}


def test_next_goals_exposes_only_flagged_items_and_keeps_last_value_per_day(
    fake_table, monkeypatch
):
    table = fake_table(
        [
            {
                "ItemID": "Goal",
                "Timestamp": "2026-03-01T08:00:00",
                "ProgressPercentage": 10,
                "NextGoal": True,
                "Link": "https://g",
            },
            {
                "ItemID": "Goal",
                "Timestamp": "2026-03-01T20:00:00",
                "ProgressPercentage": 30,
            },
            {
                "ItemID": "Goal",
                "Timestamp": "2026-03-05T09:00:00",
                "ProgressPercentage": 50,
            },
            {
                "ItemID": "Private",
                "Timestamp": "2026-03-01T08:00:00",
                "ProgressPercentage": 99,
            },
        ]
    )
    _patch_session(monkeypatch, table)
    goals = pdi.load_next_goals()
    assert [g["name"] for g in goals] == ["Goal"]
    assert goals[0]["history"] == [("2026-03-01", 30), ("2026-03-05", 50)]
    assert goals[0]["progress"] == 50 and goals[0]["link"] == "https://g"

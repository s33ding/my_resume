import pytest

from portfolio import verify_sync as vs
from portfolio.courses_db import make_accomplishment_id


def _id(name, date):
    return make_accomplishment_id(name, date)


def test_csv_courses_are_keyed_by_the_same_id_the_table_uses(sample_csv):
    courses = vs.read_csv_courses(sample_csv)
    assert set(courses) == {
        _id("Old course", "2023-05-01"),
        _id("New exam", "2025-11-20"),
        _id("No link", "2024-01-10"),
    }
    assert "hours" not in courses[_id("New exam", "2025-11-20")]  # empty is dropped


def test_hours_compare_as_numbers():
    assert vs.normalise({"hours": "2"}) == vs.normalise({"hours": "2.0"})
    assert vs.normalise({"hours": "n/a"}) == {"hours": "n/a"}


def test_compare_reports_missing_extra_and_changed_courses():
    csv_courses = {
        "a": {"name": "A", "hours": "2"},
        "b": {"name": "B"},
        "c": {"name": "C", "hours": "3"},
    }
    table_courses = {
        "a": {"name": "A", "hours": "2.0"},
        "c": {"name": "C", "hours": "4"},
        "d": {"name": "D"},
    }
    only_csv, only_table, different = vs.compare(csv_courses, table_courses)
    assert only_csv == ["b"]
    assert only_table == ["d"]
    assert different == [("c", ["hours"])]


def test_main_exits_with_1_on_drift_and_0_when_in_sync(monkeypatch, capsys):
    courses = {"a": {"name": "A"}}
    monkeypatch.setattr(vs, "read_csv_courses", lambda: courses)
    monkeypatch.setattr(vs, "read_table_courses", lambda: courses)
    vs.main()
    assert "in sync" in capsys.readouterr().out
    monkeypatch.setattr(vs, "read_table_courses", lambda: {})
    with pytest.raises(SystemExit) as stop:
        vs.main()
    assert stop.value.code == 1

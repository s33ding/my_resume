import datetime

import pytest

from portfolio import github_private as gp


def test_token_prefers_the_environment(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", " abc ")
    assert gp._token() == "abc"


def test_monthly_counts_skip_zero_months_and_query_one_range_per_month(monkeypatch):
    class FakeDate(datetime.date):
        @classmethod
        def today(cls):
            return cls(2026, 3, 15)

    monkeypatch.setattr(gp.datetime, "date", FakeDate)
    monkeypatch.setattr(gp, "_token", lambda: "t")
    queries = []

    def fake_query(token, query):
        queries.append(query)
        return {
            "viewer": {
                "m01": {"restrictedContributionsCount": 5},
                "m02": {"restrictedContributionsCount": 0},
                "m03": {"restrictedContributionsCount": 7},
            }
        }

    monkeypatch.setattr(gp, "_query", fake_query)
    got = gp.load_private_monthly(start_year=2026)
    assert got == {"2026-01": 5, "2026-03": 7}
    assert (
        len(queries) == 1 and "m03" in queries[0] and "m04" not in queries[0]
    )  # no future months
    assert 'to:"2026-02-28T23:59:59Z"' in queries[0]


def test_error_returns_empty_dict(monkeypatch):
    monkeypatch.setattr(
        gp, "_token", lambda: (_ for _ in ()).throw(RuntimeError("no gh"))
    )
    assert gp.load_private_monthly() == {}


@pytest.mark.parametrize("year,month,last_day", [(2024, 2, "29"), (2025, 12, "31")])
def test_range_end_handles_leap_years_and_december(monkeypatch, year, month, last_day):
    class FakeDate(datetime.date):
        @classmethod
        def today(cls):
            return cls(year, 12, 31)

    monkeypatch.setattr(gp.datetime, "date", FakeDate)
    monkeypatch.setattr(gp, "_token", lambda: "t")
    seen = []
    monkeypatch.setattr(gp, "_query", lambda t, q: seen.append(q) or {"viewer": {}})
    gp.load_private_monthly(start_year=year)
    assert f"{year}-{month:02d}-{last_day}T23:59:59Z" in seen[0]

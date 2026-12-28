import datetime
import json

from portfolio import activity_analysis_llm as llm
from portfolio import activity_series as series


class _Response:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode()

    def read(self, *_):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def test_public_calendar_sums_days_per_month(monkeypatch):
    days = {
        "contributions": [
            {"date": "2026-01-01", "count": 2},
            {"date": "2026-01-02", "count": 3},
            {"date": "2026-02-01", "count": 1},
        ]
    }
    seen = []

    def fake_urlopen(request, timeout):
        seen.append(request.full_url)
        return _Response(days)

    monkeypatch.setattr(series.urllib.request, "urlopen", fake_urlopen)
    assert series.load_public_calendar(2025, 2026) == {"2026-01": 5, "2026-02": 1}
    assert seen[0].endswith("?y=2025&y=2026")


def test_stats_have_yearly_totals_and_the_first_months():
    rows = [
        {
            "month": f"2026-0{m}",
            "github_public": m,
            "github_private": m * 2,
            "iesb_subjects": 1,
            "pdi_updates": 0 if m == 1 else 2,
            "courses_completed": m % 2,
        }
        for m in range(1, 5)
    ]
    stats = series.build_stats(rows)
    assert stats["months"] == 4
    assert stats["yearly"]["2026"]["github_total"] == 30
    assert stats["pdi_first_month"] == "2026-02"
    assert stats["private_first_month"] == "2026-01"
    assert "courses_vs_github_total_lag1" in stats


def test_rows_subtract_private_from_the_calendar(monkeypatch):
    today = datetime.date.today().strftime("%Y-%m")
    monkeypatch.setattr(series, "load_transcript_from_dynamodb", lambda: [])
    monkeypatch.setattr(series, "load_pdi_monthly", lambda: {today: 4})
    monkeypatch.setattr(series, "load_private_monthly", lambda: {today: 3})
    monkeypatch.setattr(series, "load_public_calendar", lambda a, b: {today: 10})
    rows = series.build_rows()
    current = next(row for row in rows if row["month"] == today)
    assert current["github_public"] == 7 and current["github_private"] == 3
    assert current["pdi_updates"] == 4
    assert [r["month"] for r in rows] == sorted(r["month"] for r in rows)


def test_prompt_carries_the_data_and_keeps_the_json_template():
    prompt = llm.build_prompt(
        [{"month": "2026-01"}], {"top": 1}, datetime.date(2026, 3, 9)
    )
    assert "Mar 2026 is partial, up to day 9" in prompt
    assert '"month": "2026-01"' in prompt and '"top": 1' in prompt
    assert '{"headline":' in prompt


class _Bedrock:
    def __init__(self, failing):
        self.failing = failing
        self.tried = []

    def converse(self, modelId, **_):
        self.tried.append(modelId)
        if modelId in self.failing:
            raise RuntimeError("not available")
        return {
            "usage": {},
            "output": {"message": {"content": [{"text": "answer"}]}},
        }


def _patch_bedrock(monkeypatch, client):
    class Session:
        def __init__(self, profile_name):
            assert profile_name == "iesb"  # the only use of this profile

        def client(self, service, region_name):
            return client

    monkeypatch.setattr(llm.boto3, "Session", Session)


def test_ask_falls_back_to_the_next_model(monkeypatch):
    client = _Bedrock(failing={llm.MODELS[0]})
    _patch_bedrock(monkeypatch, client)
    assert llm.ask("prompt") == (llm.MODELS[1], "answer")
    assert client.tried == llm.MODELS


def test_ask_returns_none_when_every_model_fails(monkeypatch):
    _patch_bedrock(monkeypatch, _Bedrock(failing=set(llm.MODELS)))
    assert llm.ask("prompt") is None

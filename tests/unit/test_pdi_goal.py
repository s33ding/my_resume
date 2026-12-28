import pytest

from portfolio import pdi_goal


@pytest.fixture
def table(fake_table, monkeypatch):
    t = fake_table(key="ItemID")
    monkeypatch.setattr(pdi_goal, "_table", lambda: t)
    return t


def test_add_goal_registers_next_goal_at_zero(table):
    assert pdi_goal.add_goal("  New course ", "https://x") is True
    item = table.items[0]
    assert item["ItemID"] == "New course"
    assert (
        item["ProgressPercentage"] == 0
        and item["NextGoal"] is True
        and item["Link"] == "https://x"
    )


def test_add_goal_skips_an_existing_item(table):
    pdi_goal.add_goal("A")
    assert pdi_goal.add_goal("A") is False
    assert len(table.items) == 1


def test_log_progress_rejects_out_of_range_and_unknown_items(table):
    pdi_goal.add_goal("A")
    with pytest.raises(SystemExit):
        pdi_goal.log_progress("A", 101)
    with pytest.raises(SystemExit):
        pdi_goal.log_progress("Unknown", 10)


def test_log_progress_appends_a_history_row(table):
    pdi_goal.add_goal("A")
    pdi_goal.log_progress("A", 55)
    assert [i["ProgressPercentage"] for i in table.items] == [0, 55]
    assert "NextGoal" not in table.items[1]


def test_logger_dir_points_inside_this_repository():
    assert pdi_goal.LOGGER_DIR.endswith("projects/s3-progress-logger")
    assert __import__("os").path.isdir(pdi_goal.LOGGER_DIR)


def test_parse_when_backdates_with_days_ago_and_time():
    assert pdi_goal.parse_when("2026-12-27 22:00") == "2026-12-27T22:00:00"
    got = pdi_goal.parse_when("22:00", 1)
    assert got.endswith("T22:00:00")
    assert got[:10] < pdi_goal._now()[:10]


def test_log_progress_uses_given_timestamp_and_partial_name(table):
    pdi_goal.add_goal("Model Validation in Python - Datacamp")
    pdi_goal.log_progress("model validation", 85, "2026-12-27T22:00:00")
    last = table.items[-1]
    assert last["ItemID"] == "Model Validation in Python - Datacamp"
    assert last["Timestamp"] == "2026-12-27T22:00:00"


# --- back-dated timestamps -------------------------------------------------


@pytest.fixture
def frozen_now(monkeypatch):
    monkeypatch.setattr(pdi_goal, "_now", lambda: "2026-12-28T11:07:01.123456")


def test_parse_when_defaults_to_now(frozen_now):
    assert pdi_goal.parse_when() == "2026-12-28T11:07:01.123456"


def test_parse_when_yesterday_at_night(frozen_now):
    assert pdi_goal.parse_when("22:00", 1) == "2026-12-27T22:00:00"


def test_parse_when_days_ago_keeps_the_current_time(frozen_now):
    assert pdi_goal.parse_when(days_ago=2) == "2026-12-26T11:07:01.123456"


def test_parse_when_accepts_date_only_and_date_time(frozen_now):
    assert pdi_goal.parse_when("2026-12-20") == "2026-12-20T00:00:00"
    assert pdi_goal.parse_when("2026-12-20 08:30") == "2026-12-20T08:30:00"
    assert pdi_goal.parse_when("2026-12-20T08:30") == "2026-12-20T08:30:00"


@pytest.mark.parametrize("bad", ["25:00", "22:61", "abc", "2026-13-01", "ontem"])
def test_parse_when_rejects_invalid_input(frozen_now, bad):
    with pytest.raises(SystemExit, match="invalid --at"):
        pdi_goal.parse_when(bad)


def test_parse_when_rejects_future_and_negative_days(frozen_now):
    with pytest.raises(SystemExit, match="future"):
        pdi_goal.parse_when("23:00")  # today, later than now
    with pytest.raises(SystemExit, match="future"):
        pdi_goal.parse_when("2027-01-01")
    with pytest.raises(SystemExit, match="days-ago"):
        pdi_goal.parse_when("22:00", -1)


# --- partial names ------------------------------------------------------------


def _goals(table, *names):
    for n in names:
        pdi_goal.add_goal(n)


def test_partial_name_is_case_insensitive(table):
    _goals(
        table,
        "Model Validation in Python - Datacamp",
        "Jr Penetration Tester - TryHackMe",
    )
    pdi_goal.log_progress("  PENETRATION  ".strip(), 20)
    assert table.items[-1]["ItemID"] == "Jr Penetration Tester - TryHackMe"


def test_exact_name_wins_over_a_longer_partial_match(table):
    _goals(
        table,
        "Image Processing - Datacamp",
        "Image Processing - Datacamp (Skill Track)",
    )
    pdi_goal.log_progress("Image Processing - Datacamp", 10)
    assert table.items[-1]["ItemID"] == "Image Processing - Datacamp"


def test_ambiguous_partial_name_lists_candidates_and_writes_nothing(table):
    _goals(
        table,
        "Model Validation in Python - Datacamp",
        "Biomedical Image Analysis in Python - Datacamp",
    )
    before = len(table.items)
    with pytest.raises(SystemExit, match="ambiguous.*Biomedical.*Model Validation"):
        pdi_goal.log_progress("python", 50)
    assert len(table.items) == before


def test_unknown_name_lists_the_goals_and_writes_nothing(table):
    _goals(table, "Model Validation in Python - Datacamp")
    before = len(table.items)
    with pytest.raises(SystemExit, match="unknown.*Model Validation"):
        pdi_goal.log_progress("kubernetes", 50)
    assert len(table.items) == before


def test_partial_name_search_follows_scan_pages(table):
    table.scan_pages = [
        [{"ItemID": "A - X", "NextGoal": True}],
        [{"ItemID": "Model Validation in Python - Datacamp", "NextGoal": True}],
    ]
    pdi_goal.log_progress("validation", 85, "2026-12-27T22:00:00")
    assert table.items[-1]["ItemID"] == "Model Validation in Python - Datacamp"


# --- CLI ------------------------------------------------------------------------


@pytest.fixture
def cli(table, monkeypatch, frozen_now):
    calls = {"homepage": 0, "publish": 0}
    monkeypatch.setattr(
        pdi_goal,
        "regenerate_logger_homepage",
        lambda: calls.__setitem__("homepage", calls["homepage"] + 1),
    )
    from portfolio import publish_site

    monkeypatch.setattr(
        publish_site, "main", lambda: calls.__setitem__("publish", calls["publish"] + 1)
    )

    def run(*argv):
        monkeypatch.setattr("sys.argv", ["pdi_goal", *argv])
        pdi_goal.main()
        return calls

    pdi_goal.add_goal("Model Validation in Python - Datacamp")
    return run


def test_cli_backdated_progress_with_publish(cli, table):
    calls = cli(
        "progress",
        "model validation",
        "85",
        "--days-ago",
        "1",
        "--at",
        "22:00",
        "--publish",
    )
    last = table.items[-1]
    assert (last["ItemID"], last["Timestamp"], last["ProgressPercentage"]) == (
        "Model Validation in Python - Datacamp",
        "2026-12-27T22:00:00",
        85,
    )
    assert calls == {"homepage": 1, "publish": 1}


def test_cli_progress_without_publish_only_regenerates_the_homepage(cli, table):
    calls = cli("progress", "model validation", "60")
    assert table.items[-1]["Timestamp"] == "2026-12-28T11:07:01.123456"
    assert calls == {"homepage": 1, "publish": 0}


def test_cli_no_homepage_skips_the_logger_page(cli):
    assert cli("progress", "model validation", "60", "--no-homepage") == {
        "homepage": 0,
        "publish": 0,
    }


def test_cli_invalid_time_writes_nothing_and_does_not_publish(cli, table):
    before = len(table.items)
    with pytest.raises(SystemExit):
        cli("progress", "model validation", "60", "--at", "99:00", "--publish")
    assert len(table.items) == before

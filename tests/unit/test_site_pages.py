from portfolio import site_pages as af


def test_load_data_sorts_newest_first_and_fills_blanks(sample_csv):
    df = af.load_data(sample_csv)
    assert list(df["name"]) == ["New exam", "No link", "Old course"]
    assert df.loc[df["name"] == "New exam", "hours"].iloc[0] == ""
    assert df.loc[df["name"] == "No link", "expires"].iloc[0] == ""
    assert list(df["year"]) == [2025, 2024, 2023]


def test_filter_options_are_sorted_and_unique(sample_csv):
    df = af.load_data(sample_csv)
    assert (
        af.generate_year_options(df).splitlines()[0]
        == "<option value='2025'>2025</option>"
    )
    assert [
        o.split(">")[1].split("<")[0]
        for o in af.generate_platform_options(df).splitlines()
    ] == ["AWS", "KodeKloud", "Pluralsight"]
    assert len(af.generate_type_options(df).splitlines()) == 2


def test_hours_text_shows_a_dash_for_missing_values():
    assert "—" in af._hours_text("")
    assert "—" in af._hours_text("nan")
    assert af._hours_text("4.5") == "4.5"


def test_table_rows_have_a_link_only_when_the_course_has_one(sample_csv):
    rows = af.generate_table_rows(af.load_data(sample_csv))
    assert rows.count("<tr ") == 3
    assert rows.count(">View</a>") == 2
    assert 'data-expires="2028-11-20"' in rows


def test_accomplishments_html_writes_a_complete_page(sample_csv, tmp_path):
    out = tmp_path / "out" / "accomplishments.html"
    out.parent.mkdir()
    af.accomplishments_html(data=sample_csv, output_file=str(out))
    html = out.read_text(encoding="utf-8")
    assert html.lstrip().startswith("<!DOCTYPE html>") and "</html>" in html
    assert "Old course" in html and "New exam" in html


def test_transcript_series_counts_completed_and_in_progress():
    transcript = [
        {"period": "1/2024", "situacao": "Aprovado"},
        {"period": "1/2024", "situacao": "Dispensado"},
        {"period": "1/2024", "situacao": "Reprovado"},
        {"period": "2/2023", "situacao": "Aprovado"},
        {"period": "2/2024", "situacao": "Matriculado"},
    ]
    import json

    labels, approved, monthly = (
        json.loads(x) for x in af._transcript_series_js(transcript)
    )
    assert labels == ["2/2023", "1/2024"]  # chronological, only periods with approvals
    assert approved == [1, 2]
    assert (
        monthly["2024-02"] == 2 and monthly["2024-06"] == 2
    )  # semester 1 spans Feb..Jun
    assert monthly["2024-08"] == 1  # in-progress semester 2 counts
    assert monthly["2023-12"] == 1


def test_transcript_series_is_empty_without_data():
    assert af._transcript_series_js([]) == ("[]", "[]", "{}")


def test_analysis_block_escapes_html(tmp_path, monkeypatch):
    import json

    (tmp_path / "activity_analysis.json").write_text(
        json.dumps(
            {
                "headline": "<script>x</script>",
                "findings": ["a & b"],
                "caveats": [],
                "model": "m",
                "data_through": "2026-11",
            }
        )
    )
    monkeypatch.setattr(af, "DATA_DIR", tmp_path)
    block = af._analysis_html()
    assert "<script>" not in block
    assert "&lt;script&gt;" in block and "a &amp; b" in block


def test_analysis_block_is_empty_without_the_file(tmp_path, monkeypatch):
    monkeypatch.setattr(af, "DATA_DIR", tmp_path)
    assert af._analysis_html() == ""

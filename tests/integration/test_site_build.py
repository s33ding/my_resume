"""Build the real pages offline (no AWS, no network) and check what a visitor sees."""

import html.parser

from portfolio import config
from portfolio import site_pages as af
from portfolio.resume_html import create_html_resume, create_html_resume_pt


class _Check(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors = [], []
        self.void = {"meta", "link", "br", "img", "input", "hr", "source"}

    def handle_starttag(self, tag, attrs):
        if tag not in self.void:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.void:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(tag)
        else:
            self.stack.pop()


def _balanced(text):
    p = _Check()
    p.feed(text)
    return not p.errors and not p.stack


def test_english_resume_page_has_contact_and_every_job(tmp_path):
    out = tmp_path / "index.html"
    create_html_resume(config.resume_data, str(out))
    page = out.read_text(encoding="utf-8")
    assert (
        config.resume_data["contact"]["email"] in page
        and config.resume_data["name"] in page
    )
    for job in config.resume_data["experience"]:
        assert job["company"] in page
    assert _balanced(page)


def test_portuguese_resume_page_builds(tmp_path):
    out = tmp_path / "index-pt-br.html"
    create_html_resume_pt(config.resume_data_pt, str(out))
    page = out.read_text(encoding="utf-8")
    assert 'lang="pt' in page and config.resume_data_pt["contact"]["email"] in page


def test_real_course_list_builds_with_every_row(tmp_path):
    out = tmp_path / "acc.html"
    af.accomplishments_html(data=config.accomplishments_csv, output_file=str(out))
    page = out.read_text(encoding="utf-8")
    rows = sum(1 for _ in open(config.accomplishments_csv, encoding="utf-8")) - 1
    assert (
        page.count("<tr data-year=") >= rows - 5
    )  # multi-line names count as one CSV row each
    assert _balanced(page)


def test_dashboard_builds_with_goals_url_and_without_aws(tmp_path):
    out = tmp_path / "dash.html"
    af.dash_html(
        data=config.accomplishments_csv,
        output_file=str(out),
        transcript=[],
        pdi_monthly={},
        gh_private_monthly={},
        goals_api_url="https://api.example/prod/goals",
    )
    page = out.read_text(encoding="utf-8")
    assert "https://api.example/prod/goals" in page and "Next goals" in page
    assert "Active Certifications" in page


def test_dashboard_has_no_visible_course_table_but_keeps_the_chart_data(tmp_path):
    out = tmp_path / "dash.html"
    af.dash_html(
        data=config.accomplishments_csv,
        output_file=str(out),
        transcript=[],
        pdi_monthly={},
        gh_private_monthly={},
        goals_api_url="",
    )
    page = out.read_text(encoding="utf-8")
    assert '<table id="data-table" hidden' in page  # charts and the CSV report read it
    assert 'href="accomplishments.html">All ' in page  # the visible list lives there


def test_course_list_page_still_shows_its_table(tmp_path):
    out = tmp_path / "acc.html"
    af.accomplishments_html(config.accomplishments_csv, str(out))
    assert '<table id="data-table">' in out.read_text(encoding="utf-8")


def test_education_is_shown_as_completed_in_both_languages():
    assert "completed" in config.resume_data["education"]["dates"]
    assert "concluído" in config.resume_data_pt["education"]["dates"]


def test_resume_and_dashboard_pages_show_the_academic_performance(tmp_path):
    out = tmp_path / "index.html"
    create_html_resume(config.resume_data, str(out))
    assert "8.73/10" in out.read_text(encoding="utf-8")
    pt = tmp_path / "pt.html"
    create_html_resume_pt(config.resume_data_pt, str(pt))
    assert "8,73/10" in pt.read_text(encoding="utf-8")
    dash = tmp_path / "dash.html"
    af.dash_html(
        data=config.accomplishments_csv,
        output_file=str(dash),
        transcript=[],
        pdi_monthly={},
        gh_private_monthly={},
        goals_api_url="",
    )
    assert 'id="academicSection"' in dash.read_text(encoding="utf-8")


def test_shortcuts_skip_documentation_links_until_docs_are_published(
    tmp_path, monkeypatch
):
    out = tmp_path / "index.html"
    monkeypatch.setattr(config, "docs_published", False)
    create_html_resume(config.resume_data, str(out))
    assert "/docs" not in out.read_text(encoding="utf-8")
    monkeypatch.setattr(config, "docs_published", True)
    create_html_resume(config.resume_data, str(out))
    assert "/docs" in out.read_text(encoding="utf-8")


def test_dashboard_has_the_certification_filter_and_the_priority_goals(tmp_path):
    out = tmp_path / "dash.html"
    af.dash_html(
        data=config.accomplishments_csv,
        output_file=str(out),
        transcript=[],
        pdi_monthly={},
        gh_private_monthly={},
        goals_api_url="",
        priority_goals=["Goal A"],
    )
    page = out.read_text(encoding="utf-8")
    for option in ("soon", "ok", "expired", "none"):
        assert f'<option value="{option}">' in page
    assert "function renderCerts" in page and 'id="goalsSpotlight"' in page
    assert 'var PRIORITY_GOALS = ["Goal A"];' in page


def test_priority_goals_in_config_are_named_goals():
    assert config.priority_goals and all(
        isinstance(name, str) and name for name in config.priority_goals
    )

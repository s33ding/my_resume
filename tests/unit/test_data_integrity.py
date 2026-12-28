"""Rules from .kiro/steering (aws-conventions, job-tailored-resume) on real data."""

import csv
import os
import re

from portfolio import config
from portfolio.courses_db import make_accomplishment_id

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(ROOT, config.accomplishments_csv)


def _rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_csv_header_keeps_the_legacy_plataform_spelling():
    header = open(CSV_PATH, encoding="utf-8").readline().strip().split(",")
    assert header == [
        "name",
        "hours",
        "link",
        "plataform",
        "date",
        "expires",
        "type",
        "hashtag",
        "id_certificate",
        "original_link",
    ]


def test_every_course_has_a_name_and_an_iso_date():
    for r in _rows():
        assert r["name"].strip(), r
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"].strip()), (
            r["name"],
            r["date"],
        )


def test_ids_derived_from_name_and_date_are_unique():
    ids = [make_accomplishment_id(r["name"], r["date"]) for r in _rows()]
    assert len(ids) == len(set(ids))


def test_hours_are_numbers_when_present():
    for r in _rows():
        if r["hours"].strip():
            float(r["hours"])


def test_resume_languages_have_the_same_structure():
    en, pt = config.resume_data, config.resume_data_pt
    assert en["name"] == pt["name"]
    assert en["contact"] == pt["contact"] or set(en["contact"]) == set(pt["contact"])
    assert len(en["experience"]) == len(pt["experience"])


def test_both_resumes_state_the_same_years_of_experience():
    years = lambda text: re.findall(r"\b(\d+)\s+(?:years|anos)", text)  # noqa: E731
    assert (
        years(config.resume_data["about"])[:1]
        == years(config.resume_data_pt["about"])[:1]
    )


def test_no_sensitive_personal_numbers_in_the_resume_data():
    blob = repr(config.resume_data) + repr(config.resume_data_pt)
    assert not re.search(r"\d{3}\.\d{3}\.\d{3}-\d{2}", blob), "CPF pattern"
    assert not re.search(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", blob), "CNPJ pattern"


def test_current_roles_are_listed_newest_first_in_both_languages():
    for data in (config.resume_data, config.resume_data_pt):
        first = data["experience"][0]
        assert first["company"] == "NeoLabsAI"
        assert first["dates"].startswith("Jul 2026")
        assert "Kafka" in first["details"][0]
        assert "Multicloud" in first["details"][0]
        for skill in ("MongoDB", "Neo4j", "Streaming", "Web Scraping"):
            assert skill in first["details"][0]

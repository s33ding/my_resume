import json

import pytest

from portfolio import academic, config


def test_the_real_metrics_add_up_and_stay_in_the_scale():
    data = academic.load()
    assert sum(data["mentions"].values()) == data["subjects_total"] == 55
    assert 0 <= data["average"] <= data["scale_max"]


def test_inconsistent_counts_are_rejected(tmp_path):
    data = academic.load()
    data["mentions"]["SS"] += 1
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        academic.load(path)


def test_the_file_holds_no_personal_documents():
    raw = academic.PATH.read_text(encoding="utf-8")
    assert "identificação" not in raw.lower() and "CPF" not in raw
    assert "744859684f2f72594a61733d" not in raw  # the code opens the declaration
    assert "2598909" not in raw  # the identity number printed on the declaration


def test_lines_follow_the_language_and_carry_the_verification_code():
    en = " ".join(academic.education_lines("en"))
    pt = " ".join(academic.education_lines("pt"))
    assert "8.73/10" in en and "9.0-10.0" in en and "on request" in en
    assert "8,73/10" in pt and "9,0 a 10,0" in pt and "sob consulta" in pt


def test_the_resume_data_shows_the_metrics_in_both_languages():
    assert any("8.73" in x for x in config.resume_data["education"]["details"])
    assert any("8,73" in x for x in config.resume_data_pt["education"]["details"])


def test_dashboard_block_has_the_numbers_and_the_official_link():
    block = academic.dashboard_html()
    assert "8.73" in block and "<strong>" not in block
    assert "iesb.alunodigital.com.br/ValidarDocumento.aspx" in block

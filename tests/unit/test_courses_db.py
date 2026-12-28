import uuid

from portfolio.courses_db import (
    ACCOMPLISHMENTS_NAMESPACE,
    clean_value,
    make_accomplishment_id,
)


def test_id_is_deterministic():
    assert make_accomplishment_id("Kafka", "2025-12-07") == make_accomplishment_id(
        "Kafka", "2025-12-07"
    )


def test_id_ignores_surrounding_whitespace():
    assert make_accomplishment_id(" Kafka ", " 2025-12-07 ") == make_accomplishment_id(
        "Kafka", "2025-12-07"
    )


def test_id_changes_with_name_or_date():
    base = make_accomplishment_id("Kafka", "2025-12-07")
    assert base != make_accomplishment_id("Kafka 2", "2025-12-07")
    assert base != make_accomplishment_id("Kafka", "2025-12-08")


def test_id_is_a_uuid5_in_the_project_namespace():
    got = make_accomplishment_id("Kafka", "2025-12-07")
    assert got == str(uuid.uuid5(ACCOMPLISHMENTS_NAMESPACE, "Kafka|2025-12-07"))


def test_clean_normalises_empty_values():
    nan = float("nan")
    assert clean_value(None) == ""
    assert clean_value(nan) == ""
    assert clean_value("nan") == ""
    assert clean_value("  x ") == "x"
    assert clean_value(4.5) == "4.5"

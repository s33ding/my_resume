"""Tests for projects/s3-progress-logger.

Its module builds a boto3 session at import, so boto3 is patched first.
"""

import importlib.util
import os
from unittest import mock

import pandas as pd
import pytest

from tests.conftest import ROOT


@pytest.fixture(scope="module")
def logger():
    path = os.path.join(ROOT, "projects", "s3-progress-logger", "main.py")
    spec = importlib.util.spec_from_file_location("progress_logger_main", path)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch("boto3.Session"):
        spec.loader.exec_module(mod)
    return mod


def test_logger_pins_profile_bucket_and_table(logger):
    assert (logger.TABLE_NAME, logger.BUCKET_NAME) == (
        "ProgressTracker",
        "s33ding-progress",
    )
    assert logger.BASE_URL == "https://s33ding-progress.s3.amazonaws.com"


def test_progress_graph_is_a_plotly_div_with_the_item_name(logger):
    df = pd.DataFrame(
        {
            "Timestamp": pd.to_datetime(["2026-01-01", "2026-02-01"]),
            "ProgressPercentage": [10, 60],
        }
    )
    div = logger.create_progress_graph(df, "My course")
    assert "<div" in div and "My course" in div


def test_homepage_template_renders_latest_progress(logger):
    from jinja2 import Template

    html = Template(logger.HOMEPAGE_TEMPLATE).render(
        item_ids=["A"],
        latest_progress=[
            {
                "ItemID": "A",
                "ProgressPercentage": 42,
                "Timestamp": "2026-01-01T00:00:00",
            }
        ],
        base_url=logger.BASE_URL,
    )
    assert "Tracked Items" in html and "42" in html

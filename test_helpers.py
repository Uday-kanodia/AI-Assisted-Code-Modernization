# test_helpers.py
"""Tests for the helper modules: unit conversion and settings loading."""

import pytest

from config_loader import get_int, load_settings
from fleet_utils import format_percent, km_to_miles, mean


def test_km_to_miles():
    assert abs(km_to_miles(100) - 62.1371) < 0.001


def test_format_percent_does_not_truncate():
    assert format_percent(99.7) == "99.7%"


def test_mean_of_nothing_is_an_error():
    with pytest.raises(ValueError):
        mean([])


def test_value_containing_equals_sign_is_kept(tmp_path):
    cfg = tmp_path / "s.cfg"
    cfg.write_text("report_title = A = B\n")
    assert load_settings(str(cfg))["report_title"] == "A = B"


def test_unknown_key_is_reported(tmp_path):
    cfg = tmp_path / "s.cfg"
    cfg.write_text("warn_at_persent = 80\n")
    with pytest.warns(UserWarning, match="warn_at_persent"):
        load_settings(str(cfg))


def test_bad_number_is_not_hidden():
    with pytest.raises(ValueError):
        get_int({"warn_at_percent": "eighty"}, "warn_at_percent", 80)

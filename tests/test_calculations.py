"""Tests for pure deviation calculation."""
import pytest

from app.calculations.metrics import calculate_deviation


def test_deviation_negative_beyond_30_percent():
    result = calculate_deviation(5.0, 10.0)
    assert result.deviation_pct == -50.0
    assert result.warning is not None
    assert "ниже" in result.warning


def test_deviation_positive_beyond_30_percent():
    result = calculate_deviation(20.0, 10.0)
    assert result.deviation_pct == 100.0
    assert result.warning is not None
    assert "выше" in result.warning


def test_deviation_within_30_percent_no_warning():
    result = calculate_deviation(11.0, 10.0)
    assert result.deviation_pct == 10.0
    assert result.warning is None


def test_deviation_target_zero_returns_none_and_warning():
    result = calculate_deviation(5.0, 0.0)
    assert result.deviation_pct is None
    assert result.warning is not None


def test_deviation_target_none_returns_none_and_warning():
    result = calculate_deviation(5.0, None)
    assert result.deviation_pct is None
    assert result.warning is not None
    
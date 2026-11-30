"""
Tests for report submission rules.

These tests use a fake session and a fake report object,
so they do not require a database or HTTP layer.
"""
import pytest

from app.models.report import ReportStatus
from app.services.report_service import submit_report


class FakeSession:
    """Minimal session stub: records commit calls."""

    def __init__(self):
        self.committed = False

    def commit(self):
        self.committed = True

    def refresh(self, obj):
        pass


class FakeReport:
    """Minimal report stub with the fields used by submit_report."""

    def __init__(self, status: str, completeness_pct: int):
        self.status = status
        self.completeness_pct = completeness_pct


def test_submit_incomplete_report_raises():
    """completeness_pct < 90 -> ValueError('incomplete')."""
    report = FakeReport(status=ReportStatus.DRAFT, completeness_pct=50)
    db = FakeSession()

    with pytest.raises(ValueError, match="incomplete"):
        submit_report(db, report)

    assert report.status == ReportStatus.DRAFT
    assert db.committed is False


def test_submit_complete_report_approves():
    """completeness_pct >= 90 -> status becomes approved."""
    report = FakeReport(status=ReportStatus.DRAFT, completeness_pct=95)
    db = FakeSession()

    result = submit_report(db, report)

    assert result.status == ReportStatus.APPROVED
    assert db.committed is True


def test_submit_boundary_90_is_allowed():
    """Exactly 90% is enough to submit."""
    report = FakeReport(status=ReportStatus.DRAFT, completeness_pct=90)
    db = FakeSession()

    result = submit_report(db, report)

    assert result.status == ReportStatus.APPROVED


def test_submit_already_approved_raises():
    """Approved report cannot be submitted again -> ValueError('already approved')."""
    report = FakeReport(status=ReportStatus.APPROVED, completeness_pct=100)
    db = FakeSession()

    with pytest.raises(ValueError, match="already approved"):
        submit_report(db, report)

    assert db.committed is False
    
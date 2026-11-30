"""
Report service: creating report drafts and approving them.

Aggregation and completeness calculation are delegated to pure modules
(app.calculations.completeness).
"""
from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from app.calculations.completeness import calculate_completeness
from app.calculations.metrics import calculate_deviation
from app.models import Event, Indicator, Project, Report, ReportStatus
from app.schemas.report import ReportCreate, ReportSummary


def _events_in_period(
    db: Session, project_id: int, period_start: date, period_end: date
) -> list[Event]:
    return (
        db.query(Event)
        .filter(
            Event.project_id == project_id,
            Event.date >= period_start,
            Event.date <= period_end,
        )
        .all()
    )


def _indicators_in_period(
    db: Session, project_id: int, period_start: date, period_end: date
) -> list[Indicator]:
    """Indicators of the project whose event falls within the period."""
    return (
        db.query(Indicator)
        .join(Event, Indicator.event_id == Event.id)
        .filter(
            Indicator.project_id == project_id,
            Event.date >= period_start,
            Event.date <= period_end,
        )
        .all()
    )


def _build_summary(indicators: list[Indicator]) -> ReportSummary:
    warnings: list[str] = []
    indicators_with_target = 0

    for ind in indicators:
        if ind.target_value is not None and ind.target_value != 0:
            indicators_with_target += 1
        deviation = calculate_deviation(ind.value, ind.target_value)
        if deviation.warning:
            warnings.append(f"{ind.name}: {deviation.warning}")

    return ReportSummary(
        indicators_total=len(indicators),
        indicators_with_target=indicators_with_target,
        warnings=warnings,
    )


def create_report(db: Session, project: Project, payload: ReportCreate) -> Report:
    events = _events_in_period(db, project.id, payload.period_start, payload.period_end)
    indicators = _indicators_in_period(
        db, project.id, payload.period_start, payload.period_end
    )

    completeness = calculate_completeness(project, events, indicators)
    summary = _build_summary(indicators)

    report = Report(
        project_id=project.id,
        period_start=payload.period_start,
        period_end=payload.period_end,
        status=ReportStatus.DRAFT,
        completeness_pct=completeness,
        summary=summary.model_dump(),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def submit_report(db: Session, report: Report) -> Report:
    """
    Approve a report draft.

    Rules:
    - Already approved -> ValueError('already approved') -> 409
    - completeness_pct < 90 -> ValueError('incomplete') -> 400
    """
    if report.status == ReportStatus.APPROVED:
        raise ValueError("already approved")
    if report.completeness_pct < 90:
        raise ValueError("incomplete")
    report.status = ReportStatus.APPROVED
    db.commit()
    db.refresh(report)
    return report

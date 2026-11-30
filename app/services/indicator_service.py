"""
Indicator service: business logic for creating project indicators.

Delegates deviation calculation to the pure module app.calculations.metrics.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.calculations.metrics import calculate_deviation
from app.models import Event, Indicator, Project
from app.schemas.indicator import IndicatorCreate, IndicatorResponse


def _get_event_of_project(
    db: Session, project_id: int, event_id: int
) -> Event | None:
    """Return the event if it exists and belongs to the given project."""
    return (
        db.query(Event)
        .filter(Event.id == event_id, Event.project_id == project_id)
        .first()
    )


def create_indicator(
    db: Session, project: Project, payload: IndicatorCreate
) -> IndicatorResponse:
    """
    Create a new indicator for the given project.

    If event_id is provided, it must reference an event of the same project.
    Raises ValueError if the event does not exist or belongs to another project
    (the API layer maps this to 404).
    """
    if payload.event_id is not None:
        event = _get_event_of_project(db, project.id, payload.event_id)
        if event is None:
            raise ValueError("event_id does not belong to this project")

    indicator = Indicator(
        project_id=project.id,
        event_id=payload.event_id,
        name=payload.name,
        indicator_type=payload.indicator_type,
        value=payload.value,
        target_value=payload.target_value,
        unit=payload.unit,
        period=payload.period,
    )
    db.add(indicator)
    db.commit()
    db.refresh(indicator)

    deviation = calculate_deviation(indicator.value, indicator.target_value)

    return IndicatorResponse(
        id=indicator.id,
        name=indicator.name,
        indicator_type=indicator.indicator_type,
        value=indicator.value,
        target_value=indicator.target_value,
        unit=indicator.unit,
        period=indicator.period,
        event_id=indicator.event_id,
        deviation_pct=deviation.deviation_pct,
        warning=deviation.warning,
    )

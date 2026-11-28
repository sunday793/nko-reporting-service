"""
Pure completeness calculation for a report draft.

This module has no dependency on the database or HTTP layer.
It receives already-filtered domain objects (or dicts) for the reporting period
and returns the completeness percentage as defined in the specification.

Formula from the specification:
    completeness_pct = 100 * passed_checks / total_checks, rounded to integer.

Checks:
    - Project: name, fpg_grant_id, start_date, end_date (4 checks).
    - Each event: title, date, description, at least one participant,
      at least one attachment (5 checks per event).
    - Each indicator: name, indicator_type, value, unit,
      valid event_id belonging to the same project (5 checks per indicator).
    - If the period has no events OR no indicators, completeness_pct = 0.
"""
from __future__ import annotations

from typing import Any, Protocol


class HasProjectFields(Protocol):
    """Minimal protocol for the project object used by completeness."""

    name: Any
    fpg_grant_id: Any
    start_date: Any
    end_date: Any


class HasEventFields(Protocol):
    id: int
    title: Any
    date: Any
    description: Any
    participants: Any
    attachments: Any


class HasIndicatorFields(Protocol):
    """Minimal protocol for an indicator object used by completeness."""

    name: Any
    indicator_type: Any
    value: Any
    unit: Any
    event_id: Any


def _is_filled(value: Any) -> bool:
    """
    Return True if the value is considered 'filled'.

    - None -> False
    - Empty string -> False
    - Empty list/dict -> False
    - Zero (0) is considered filled (a numeric zero is a valid value)
    """
    if value is None:
        return False
    if isinstance(value, str) and value.strip() == "":
        return False
    if isinstance(value, (list, dict)) and len(value) == 0:
        return False
    return True


def _project_checks(project: HasProjectFields) -> tuple[int, int]:
    """Return (passed, total) checks for the project card."""
    checks = [
        _is_filled(project.name),
        _is_filled(project.fpg_grant_id),
        _is_filled(project.start_date),
        _is_filled(project.end_date),
    ]
    return sum(checks), len(checks)


def _event_checks(event: HasEventFields) -> tuple[int, int]:
    """Return (passed, total) checks for a single event."""
    checks = [
        _is_filled(event.title),
        _is_filled(event.date),
        _is_filled(event.description),
        _is_filled(event.participants),
        _is_filled(event.attachments),
    ]
    return sum(checks), len(checks)


def _indicator_checks(
    indicator: HasIndicatorFields, valid_event_ids: set[int]
) -> tuple[int, int]:
    """Return (passed, total) checks for a single indicator."""
    checks = [
        _is_filled(indicator.name),
        _is_filled(indicator.indicator_type),
        _is_filled(indicator.value),
        _is_filled(indicator.unit),
        indicator.event_id is not None and indicator.event_id in valid_event_ids,
    ]
    return sum(checks), len(checks)


def calculate_completeness(
    project: HasProjectFields,
    events: list[HasEventFields],
    indicators: list[HasIndicatorFields],
) -> int:
    """
    Calculate completeness percentage for a report draft.

    Args:
        project: project card (must expose name, fpg_grant_id, start_date, end_date).
        events: events of the project filtered by the reporting period (inclusive).
        indicators: indicators of the project filtered by the reporting period (inclusive).

    Returns:
        Integer percentage in [0, 100], rounded to the nearest integer.
        Returns 0 if there are no events OR no indicators in the period.
    """
    if not events or not indicators:
        return 0

    passed = 0
    total = 0

    project_passed, project_total = _project_checks(project)
    passed += project_passed
    total += project_total

    valid_event_ids = {event.id for event in events}  # type: ignore[attr-defined]

    for event in events:
        event_passed, event_total = _event_checks(event)
        passed += event_passed
        total += event_total

    for indicator in indicators:
        ind_passed, ind_total = _indicator_checks(indicator, valid_event_ids)
        passed += ind_passed
        total += ind_total

    if total == 0:
        return 0

    return round(100 * passed / total)
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from app.calculations.completeness import calculate_completeness


@dataclass
class FakeProject:
    name: str | None = "Project"
    fpg_grant_id: str | None = "ФПГ-2024-001"
    start_date: Any = date(2024, 1, 1)
    end_date: Any = date(2024, 12, 31)


@dataclass
class FakeEvent:
    id: int = 1
    title: str | None = "Event"
    date: Any = date(2024, 1, 15)
    description: str | None = "Description"
    participants: list = field(default_factory=lambda: [{"pseudonym": "P-a1b2c3d4"}])
    attachments: list = field(default_factory=lambda: [{"file_name": "f.jpg"}])


@dataclass
class FakeIndicator:
    name: str | None = "Indicator"
    indicator_type: str | None = "количественный"
    value: float | None = 5.0
    unit: str | None = "шт"
    event_id: int | None = 1


def test_full_completeness_returns_100():
    project = FakeProject()
    events = [FakeEvent()]
    indicators = [FakeIndicator()]

    assert calculate_completeness(project, events, indicators) == 100


def test_empty_period_returns_zero():
    project = FakeProject()
    assert calculate_completeness(project, [], []) == 0
    assert calculate_completeness(project, [], [FakeIndicator()]) == 0
    assert calculate_completeness(project, [FakeEvent()], []) == 0


def test_missing_project_field_reduces_completeness():
    project = FakeProject(name=None)
    events = [FakeEvent()]
    indicators = [FakeIndicator()]

    # 14 total checks, 13 passed -> 93%
    assert calculate_completeness(project, events, indicators) == 93


def test_event_without_participants_reduces_completeness():
    project = FakeProject()
    events = [FakeEvent(participants=[])]
    indicators = [FakeIndicator()]

    # 14 checks, 13 passed -> 93%
    assert calculate_completeness(project, events, indicators) == 93


def test_event_without_attachments_reduces_completeness():
    project = FakeProject()
    events = [FakeEvent(attachments=[])]
    indicators = [FakeIndicator()]

    assert calculate_completeness(project, events, indicators) == 93


def test_indicator_with_invalid_event_id_reduces_completeness():
    project = FakeProject()
    events = [FakeEvent(id=1)]
    indicators = [FakeIndicator(event_id=999)]  # does not belong to the project

    assert calculate_completeness(project, events, indicators) == 93


def test_indicator_without_event_id_reduces_completeness():
    project = FakeProject()
    events = [FakeEvent(id=1)]
    indicators = [FakeIndicator(event_id=None)]

    assert calculate_completeness(project, events, indicators) == 93


def test_zero_value_is_considered_filled():
    """A numeric zero is a valid value, not a missing one."""
    project = FakeProject()
    events = [FakeEvent()]
    indicators = [FakeIndicator(value=0.0)]

    assert calculate_completeness(project, events, indicators) == 100
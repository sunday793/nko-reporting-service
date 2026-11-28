from datetime import date
import pytest
from pydantic import ValidationError

from app.models.event import Event
from app.schemas.event import EventResponse
from app.schemas.indicator import IndicatorCreate
from app.schemas.report import ReportCreate


def test_report_create_valid_period():
    report = ReportCreate(
        project_id=1, period_start=date(2024, 1, 1), period_end=date(2024, 12, 31)
    )
    assert report.period_start == date(2024, 1, 1)


def test_report_create_same_dates_allowed():
    report = ReportCreate(
        project_id=1, period_start=date(2024, 1, 1), period_end=date(2024, 1, 1)
    )
    assert report.period_start == report.period_end


def test_report_create_invalid_period_rejected():
    with pytest.raises(ValidationError):
        ReportCreate(
            project_id=1, period_start=date(2024, 12, 31), period_end=date(2024, 1, 1)
        )


def test_qualitative_indicator_within_range():
    ind = IndicatorCreate(
        name="Quality", indicator_type="качественный", value=4, unit="score"
    )
    assert ind.value == 4


def test_qualitative_indicator_out_of_range_rejected():
    with pytest.raises(ValidationError):
        IndicatorCreate(
            name="Quality", indicator_type="качественный", value=7, unit="score"
        )


def test_quantitative_indicator_allows_large_value():
    ind = IndicatorCreate(
        name="Consultations", indicator_type="количественный", value=1000, unit="шт"
    )
    assert ind.value == 1000


def test_unknown_indicator_type_rejected():
    with pytest.raises(ValidationError):
        IndicatorCreate(name="X", indicator_type="unknown", value=1, unit="шт")


def test_event_response_computes_participant_count_from_orm():
    """EventResponse.participant_count is computed from ORM participants list."""
    event = Event(
        id=1,
        project_id=1,
        title="Test event",
        date=date(2024, 1, 15),
        location="Moscow",
        description="desc",
        participants=[
            {"pseudonym": "P-a1b2c3d4", "category": "volunteer"},
            {"pseudonym": "P-12345678", "category": "beneficiary"},
        ],
        attachments=[
            {
                "file_name": "photo.jpg",
                "material_type": "photo",
                "url": "https://example.com/photo.jpg",
            },
        ],
    )

    response = EventResponse.model_validate(event)

    assert response.id == 1
    assert response.participant_count == 2
    assert len(response.participants) == 2


def test_event_response_handles_empty_participants():
    """participant_count is 0 when participants list is empty."""
    event = Event(
        id=2,
        project_id=1,
        title="Empty event",
        date=date(2024, 2, 1),
        participants=[],
        attachments=[],
    )

    response = EventResponse.model_validate(event)

    assert response.participant_count == 0
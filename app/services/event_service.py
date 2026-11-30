"""
Event service: business logic for creating project events.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Event, Project
from app.schemas.event import EventCreate


def create_event(db: Session, project: Project, payload: EventCreate) -> Event:
    """Create a new event for the given project and persist it."""
    event = Event(
        project_id=project.id,
        title=payload.title,
        date=payload.date,
        location=payload.location,
        description=payload.description,
        participants=[p.model_dump() for p in payload.participants],
        attachments=[a.model_dump() for a in payload.attachments],
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

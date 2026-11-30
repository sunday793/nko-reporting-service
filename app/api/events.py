"""
Event API endpoints.

POST /api/v1/projects/{project_id}/events - create an event for a project
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.event import EventCreate, EventResponse
from app.services import event_service, project_service

router = APIRouter(prefix="/api/v1/projects", tags=["events"])


@router.post(
    "/{project_id}/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    project_id: int, payload: EventCreate, db: Session = Depends(get_db)
):
    project = project_service.get_project(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    return event_service.create_event(db, project, payload)

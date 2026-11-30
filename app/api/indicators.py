"""
Indicator API endpoints.

POST /api/v1/projects/{project_id}/indicators - create a project indicator
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.indicator import IndicatorCreate, IndicatorResponse
from app.services import indicator_service, project_service

router = APIRouter(prefix="/api/v1/projects", tags=["indicators"])


@router.post(
    "/{project_id}/indicators",
    response_model=IndicatorResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_indicator(
    project_id: int, payload: IndicatorCreate, db: Session = Depends(get_db)
):
    project = project_service.get_project(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )

    try:
        return indicator_service.create_indicator(db, project, payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    
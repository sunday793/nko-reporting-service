"""
Report API endpoints.

POST /api/v1/reports                    - create a report draft
POST /api/v1/reports/{report_id}/submit - approve a report
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Report
from app.schemas.report import ReportCreate, ReportResponse
from app.services import project_service, report_service

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.post("", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(payload: ReportCreate, db: Session = Depends(get_db)):
    project = project_service.get_project(db, payload.project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    return report_service.create_report(db, project, payload)


@router.post("/{report_id}/submit", response_model=ReportResponse)
def submit_report(report_id: int, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Report not found"
        )
    try:
        return report_service.submit_report(db, report)
    except ValueError as exc:
        message = str(exc)
        if message == "already approved":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Report is already approved",
            ) from exc
        if message == "incomplete":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Report completeness is below 90%",
            ) from exc
        raise
    
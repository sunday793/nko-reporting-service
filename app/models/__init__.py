# Import all models here so Alembic can discover them for autogenerate.
from app.models.project import Project
from app.models.event import Event
from app.models.indicator import Indicator
from app.models.history import ProjectHistory
from app.models.report import Report, ReportStatus

__all__ = [
    "Project",
    "Event",
    "Indicator",
    "ProjectHistory",
    "Report",
    "ReportStatus",
]
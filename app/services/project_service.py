"""
Project service: business logic for creating and updating projects.

History of changes is recorded in ProjectHistory only for fields
that actually changed (old_value != new_value).
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Project, ProjectHistory
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_project(db: Session, payload: ProjectCreate) -> Project:
    """Create a new project and persist it."""
    project = Project(
        name=payload.name,
        fpg_grant_id=payload.fpg_grant_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        org_size=payload.org_size,
        description=payload.description,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project(db: Session, project_id: int) -> Project | None:
    """Return a project by id, or None if not found."""
    return db.get(Project, project_id)


def update_project(
    db: Session, project: Project, payload: ProjectUpdate
) -> Project:
    """
    Update project fields and record a history entry for each changed field.

    Only fields explicitly provided by the client are considered
    (exclude_unset=True), so partial updates do not overwrite existing values.
    """
    changes = payload.model_dump(exclude_unset=True)

    for field_name, new_value in changes.items():
        old_value = getattr(project, field_name)

        if old_value == new_value:
            continue

        db.add(
            ProjectHistory(
                project_id=project.id,
                field_name=field_name,
                old_value=None if old_value is None else str(old_value),
                new_value=None if new_value is None else str(new_value),
            )
        )
        setattr(project, field_name, new_value)

    db.commit()
    db.refresh(project)
    return project
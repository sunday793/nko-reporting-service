"""
Idempotent seed script for reference and demo data.

Run after `alembic upgrade head`:
    python -m app.seed

Safe to run multiple times: existing rows are not duplicated.
"""
from __future__ import annotations

import logging
from datetime import date

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Project

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


# Demo project used to verify the API right after `docker compose up`.
# The grant id follows the FPG format: ФПГ-<year>-<number>.
DEMO_PROJECT = {
    "name": "Демо-проект: консультации для пожилых",
    "fpg_grant_id": "ФПГ-2024-001",
    "start_date": date(2024, 1, 1),
    "end_date": date(2024, 12, 31),
    "org_size": 5,
    "description": "Демонстрационный проект для проверки API после запуска.",
}


def seed_reference_data(db) -> None:
    """
    Seed reference tables (dictionaries).

    Currently there are no reference tables in the schema.
    Add blocks here when dictionaries are introduced, e.g.:

        existing = db.execute(select(MaterialType)).scalars().first()
        if existing is None:
            db.add_all([...])
            db.commit()
    """
    logger.info("Reference data: nothing to seed yet.")


def seed_demo_project(db) -> None:
    """
    Create a demo project if it does not exist yet.

    Idempotency is guaranteed by the unique fpg_grant_id check.
    """
    existing = db.execute(
        select(Project).where(Project.fpg_grant_id == DEMO_PROJECT["fpg_grant_id"])
    ).scalar_one_or_none()

    if existing is not None:
        logger.info("Demo project already exists (id=%s), skipping.", existing.id)
        return

    project = Project(**DEMO_PROJECT)
    db.add(project)
    db.commit()
    db.refresh(project)
    logger.info("Demo project created (id=%s).", project.id)


def seed() -> None:
    """Entry point: run all seed steps in a single session."""
    db = SessionLocal()
    try:
        seed_reference_data(db)
        seed_demo_project(db)
        logger.info("Seed completed successfully.")
    except Exception:
        db.rollback()
        logger.exception("Seed failed, transaction rolled back.")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
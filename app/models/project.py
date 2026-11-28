from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    fpg_grant_id = Column(String(64), nullable=False, unique=True, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    org_size = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    events = relationship(
        "Event", back_populates="project", cascade="all, delete-orphan"
    )
    indicators = relationship(
        "Indicator", back_populates="project", cascade="all, delete-orphan"
    )
    reports = relationship(
        "Report", back_populates="project", cascade="all, delete-orphan"
    )
    history = relationship(
        "ProjectHistory", back_populates="project", cascade="all, delete-orphan"
    )
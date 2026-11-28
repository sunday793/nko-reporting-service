from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    location = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)

    # participants: list of {pseudonym: "P-xxxxxxxx", category: "..."}
    participants = Column(JSONB, nullable=False, default=list)
    # attachments: list of {file_name, material_type, url}
    attachments = Column(JSONB, nullable=False, default=list)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="events")
    indicators = relationship(
        "Indicator", back_populates="event", cascade="all, delete-orphan"
    )
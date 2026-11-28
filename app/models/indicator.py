from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import relationship

from app.database import Base


class IndicatorType(str, Enum):
    QUANTITATIVE = "количественный"
    QUALITATIVE = "качественный"


class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_id = Column(
        Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=True, index=True
    )
    name = Column(String(255), nullable=False)
    indicator_type = Column(String(32), nullable=False)
    value = Column(Float, nullable=False)
    target_value = Column(Float, nullable=True)
    unit = Column(String(64), nullable=False)
    period = Column(String(64), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="indicators")
    event = relationship("Event", back_populates="indicators")
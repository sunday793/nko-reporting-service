import re
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


# Pseudonym format: P-<8 hex characters>, e.g. P-a1b2c3d4.
# Real personal data (names) must never be accepted or stored.
PSEUDONYM_PATTERN = re.compile(r"^P-[0-9a-fA-F]{8}$")


class Participant(BaseModel):
    """Anonymized event participant. Only pseudonym and category are allowed."""

    pseudonym: str = Field(..., max_length=16)
    category: str = Field(..., min_length=1, max_length=64)

    @field_validator("pseudonym")
    @classmethod
    def validate_pseudonym(cls, v: str) -> str:
        if not PSEUDONYM_PATTERN.match(v):
            raise ValueError(
                "pseudonym must match format P-<8 hex characters>, e.g. P-a1b2c3d4"
            )
        return v


class Attachment(BaseModel):
    """Supporting material attached to an event."""

    file_name: str = Field(..., min_length=1, max_length=255)
    material_type: str = Field(..., min_length=1, max_length=64)
    url: str = Field(..., min_length=1, max_length=512)


class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    date: date
    location: str | None = Field(None, max_length=255)
    description: str | None = None
    participants: list[Participant] = Field(default_factory=list)
    attachments: list[Attachment] = Field(default_factory=list)


class EventCreate(EventBase):
    """Payload for POST /api/v1/projects/{project_id}/events."""


class EventResponse(EventBase):
    model_config = ConfigDict(from_attributes=True)

    id: int

    @computed_field
    @property
    def participant_count(self) -> int:
        """Number of participants, computed from the participants list."""
        return len(self.participants or [])


class EventRead(EventBase):
    """Internal read schema without participant_count (for nested use)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
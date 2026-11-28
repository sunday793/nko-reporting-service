import re
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# FPG grant id format: ФПГ-<year>-<number>
FPG_GRANT_ID_PATTERN = re.compile(r"^ФПГ-\d{4}-\d+$")


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    fpg_grant_id: str = Field(..., max_length=64)
    start_date: date
    end_date: date
    org_size: int = Field(..., ge=1, le=50)
    description: str | None = None

    @field_validator("fpg_grant_id")
    @classmethod
    def validate_fpg_grant_id(cls, v: str) -> str:
        if not FPG_GRANT_ID_PATTERN.match(v):
            raise ValueError("fpg_grant_id must match format ФПГ-<year>-<number>")
        return v

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectBase":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class ProjectCreate(ProjectBase):
    """Payload for POST /api/v1/projects."""


class ProjectUpdate(BaseModel):
    """Payload for PUT /api/v1/projects/{project_id}. All fields optional."""

    name: str | None = Field(None, min_length=1, max_length=255)
    fpg_grant_id: str | None = Field(None, max_length=64)
    start_date: date | None = None
    end_date: date | None = None
    org_size: int | None = Field(None, ge=1, le=50)
    description: str | None = None

    @field_validator("fpg_grant_id")
    @classmethod
    def validate_fpg_grant_id(cls, v: str | None) -> str | None:
        if v is not None and not FPG_GRANT_ID_PATTERN.match(v):
            raise ValueError("fpg_grant_id must match format ФПГ-<year>-<number>")
        return v

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectUpdate":
        # Only validate when both dates are provided.
        if self.start_date is not None and self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("end_date must be greater than or equal to start_date")
        return self


class ProjectResponse(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

IndicatorTypeLiteral = Literal["количественный", "качественный"]


class IndicatorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    indicator_type: IndicatorTypeLiteral
    value: float
    target_value: float | None = None
    unit: str = Field(..., min_length=1, max_length=64)
    period: str | None = Field(None, max_length=64)
    event_id: int | None = None

    @model_validator(mode="after")
    def validate_qualitative_range(self) -> "IndicatorBase":
        # Qualitative indicators must be in the 1-5 range (per specification).
        if self.indicator_type == "качественный":
            if not (1 <= self.value <= 5):
                raise ValueError(
                    "qualitative indicator value must be between 1 and 5"
                )
        return self


class IndicatorCreate(IndicatorBase):
    """Payload for POST /api/v1/projects/{project_id}/indicators."""


class IndicatorResponse(IndicatorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    deviation_pct: float | None = None
    warning: str | None = None
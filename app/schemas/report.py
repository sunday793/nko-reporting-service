from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Report lifecycle statuses, as defined in the specification.
REPORT_STATUS_DRAFT = "черновик"
REPORT_STATUS_APPROVED = "утверждён"


class ReportSummary(BaseModel):
    """Aggregated summary of a report draft."""

    indicators_total: int
    indicators_with_target: int
    warnings: list[str] = Field(default_factory=list)


class ReportCreate(BaseModel):
    """Payload for POST /api/v1/reports."""

    project_id: int
    period_start: date
    period_end: date

    @model_validator(mode="after")
    def validate_period(self) -> "ReportCreate":
        if self.period_end < self.period_start:
            raise ValueError("period_end must be greater than or equal to period_start")
        return self


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    period_start: date
    period_end: date
    status: str
    summary: ReportSummary
    completeness_pct: int
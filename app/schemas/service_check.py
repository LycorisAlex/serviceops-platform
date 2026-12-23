from datetime import datetime
from typing import Literal, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class ServiceCheckResponse(BaseModel):
    id: int
    service_id: int
    is_up: bool
    status_code: int | None
    response_time_ms: float
    error: str | None
    checked_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ServiceCheckHistoryResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ServiceCheckResponse]


class ServiceCheckQuery(BaseModel):
    is_up: bool | None = None
    status_code: int | None = Field(default=None, ge=100, le=599)
    checked_from: AwareDatetime | None = None
    checked_to: AwareDatetime | None = None
    sort_order: Literal["asc", "desc"] = "desc"
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_checked_date(self) -> Self:
        if (
            self.checked_from is not None
            and self.checked_to is not None
            and self.checked_from > self.checked_to
        ):
            raise ValueError("Invalid check date")

        return self

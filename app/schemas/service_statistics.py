from typing import Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    model_validator,
)


class ServiceStatisticsQuery(BaseModel):
    checked_from: AwareDatetime | None = None
    checked_to: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_checked_date(self) -> Self:
        if (
            self.checked_from is not None
            and self.checked_to is not None
            and self.checked_from > self.checked_to
        ):
            raise ValueError("Invalid check date")

        return self


class AvailabilityStatistics(BaseModel):
    total_checks: int
    successful_checks: int
    failed_checks: int
    availability_percent: float | None


class LatencyStatistics(BaseModel):
    min_ms: float | None
    max_ms: float | None
    avg_ms: float | None
    p50_ms: float | None
    p95_ms: float | None
    p99_ms: float | None


class ServiceStatisticsResponse(BaseModel):
    service_id: int
    checked_from: AwareDatetime | None
    checked_to: AwareDatetime | None
    availability: AvailabilityStatistics
    latency: LatencyStatistics

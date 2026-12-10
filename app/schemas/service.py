from typing import Annotated

from pydantic import BaseModel, HttpUrl, StringConstraints


class ServiceCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    url: HttpUrl
    monitoring_enabled: bool = False


class ServiceUpdate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    url: HttpUrl
    monitoring_enabled: bool


class ServiceResponse(BaseModel):
    id: int
    name: str
    url: HttpUrl
    monitoring_enabled: bool


class ServiceCheck(BaseModel):
    service_id: int
    is_up: bool
    status_code: int | None
    response_time_ms: float
    error: str | None

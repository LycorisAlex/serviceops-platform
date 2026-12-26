from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.service import (
    ServiceCheck,
    ServiceCreate,
    ServiceResponse,
    ServiceUpdate,
)
from app.schemas.service_check import (
    ServiceCheckHistoryResponse,
    ServiceCheckQuery,
)
from app.schemas.service_statistics import (
    ServiceStatisticsQuery,
    ServiceStatisticsResponse,
)
from app.services import service_service

router = APIRouter(prefix="/services", tags=["Services"])


@router.post(
    "",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_service(data: ServiceCreate):
    try:
        result = await service_service.create_service(
            name=data.name,
            url=str(data.url),
            monitoring_enabled=data.monitoring_enabled,
        )
        return result
    except service_service.ServiceAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Service with this URL already exists",
        )


@router.get("", response_model=list[ServiceResponse], status_code=status.HTTP_200_OK)
async def get_services():
    result = await service_service.get_services()
    return result


@router.get("/{id}", response_model=ServiceResponse, status_code=status.HTTP_200_OK)
async def get_service(id: int):
    try:
        result = await service_service.get_service(id)
        return result
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )


@router.put("/{id}", response_model=ServiceResponse, status_code=status.HTTP_200_OK)
async def update_service(id: int, data: ServiceUpdate):
    try:
        result = await service_service.update_service(
            id,
            name=data.name,
            url=str(data.url),
            monitoring_enabled=data.monitoring_enabled,
        )
        return result
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )
    except service_service.ServiceAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Service with this URL already exists",
        )


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(id: int):
    try:
        await service_service.delete_service(id)
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )


@router.post("/{id}/check", response_model=ServiceCheck, status_code=status.HTTP_200_OK)
async def check_service(id: int):
    try:
        result = await service_service.check_service(id)
        return result
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )


@router.get(
    "/{id}/checks",
    response_model=ServiceCheckHistoryResponse,
    status_code=status.HTTP_200_OK,
)
async def get_service_history(id: int, query: Annotated[ServiceCheckQuery, Query()]):
    try:
        result = await service_service.get_service_history(id, query)
        return result
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )


@router.get(
    "/{id}/statistics",
    response_model=ServiceStatisticsResponse,
    status_code=status.HTTP_200_OK,
)
async def get_service_statistics(
    id: int, query: Annotated[ServiceStatisticsQuery, Query()]
):
    try:
        result = await service_service.get_service_statistics(id, query)
        return result
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )

from fastapi import APIRouter, HTTPException, status

from app.schemas.service import (
    ServiceCheck,
    ServiceCreate,
    ServiceResponse,
    ServiceUpdate,
)
from app.services import service_service

router = APIRouter(prefix="/services", tags=["Services"])


@router.post(
    "",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_service(data: ServiceCreate):
    try:
        return service_service.create_service(
            name=data.name,
            url=str(data.url), monitoring_enabled=data.monitoring_enabled,
        )
    except service_service.ServiceAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Service with this URL already exists",
        )


@router.get("", response_model=list[ServiceResponse], status_code=status.HTTP_200_OK)
def get_services():
    return service_service.get_services()


@router.get("/{id}", response_model=ServiceResponse, status_code=status.HTTP_200_OK)
def get_service(id: int):
    try:
        return service_service.get_service(id)
    except service_service.ServiceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service with this id not found",
        )


@router.put("/{id}", response_model=ServiceResponse, status_code=status.HTTP_200_OK)
def update_service(id: int, data: ServiceUpdate):
    try:
        return service_service.update_service(id, name=data.name, url=str(data.url), monitoring_enabled=data.monitoring_enabled)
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
def delete_service(id: int):
    try:
        service_service.delete_service(id)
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

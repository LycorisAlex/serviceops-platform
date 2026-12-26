from sqlalchemy.exc import IntegrityError

from app.database import async_session
from app.monitoring import checker
from app.repositories import service_check_repository, service_repository
from app.schemas.service_check import (
    ServiceCheckHistoryResponse,
    ServiceCheckQuery,
    ServiceCheckResponse,
)
from app.schemas.service_statistics import (
    AvailabilityStatistics,
    LatencyStatistics,
    ServiceStatisticsQuery,
    ServiceStatisticsResponse,
)


class ServiceAlreadyExistsError(Exception):
    pass


class ServiceNotFoundError(Exception):
    pass


async def create_service(name: str, url: str, monitoring_enabled: bool):
    try:
        async with async_session() as session, session.begin():
            existing_service = await service_repository.get_by_url(session, url)

            if existing_service is not None:
                raise ServiceAlreadyExistsError("Service with this URL already exists")

            return await service_repository.create(
                session, name, url, monitoring_enabled
            )
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise ServiceAlreadyExistsError(
                "Service with this URL already exists"
            ) from exc

        raise


async def get_services():
    async with async_session() as session:
        return await service_repository.get_all(session)


async def get_service(id: int):
    async with async_session() as session:
        existing_service = await service_repository.get_by_id(session, id)

        if existing_service is None:
            raise ServiceNotFoundError("Service with this id not found")

        return existing_service


async def update_service(id: int, name: str, url: str, monitoring_enabled: bool):
    try:
        async with async_session() as session, session.begin():
            existing_service = await service_repository.get_by_id(session, id)
            url_owner = await service_repository.get_by_url(session, url)

            if existing_service is None:
                raise ServiceNotFoundError("Service with this id not found")

            if (url_owner is not None) and (url_owner.id != id):
                raise ServiceAlreadyExistsError("Service with this URL already exists")

            result = await service_repository.update_by_id(
                session, id, name, url, monitoring_enabled
            )

            if result is None:
                raise ServiceNotFoundError("Service with this id not found")
            return result
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise ServiceAlreadyExistsError(
                "Service with this URL already exists"
            ) from exc

        raise


async def delete_service(id: int):
    async with async_session() as session, session.begin():
        existing_service = await service_repository.get_by_id(session, id)

        if existing_service is None:
            raise ServiceNotFoundError("Service with this id not found")

        result = await service_repository.delete_by_id(session, id)

        if result is None:
            raise ServiceNotFoundError("Service with this id not found")

        return result


async def check_service(id: int):
    async with async_session() as session:
        existing_service = await service_repository.get_by_id(session, id)

        if existing_service is None:
            raise ServiceNotFoundError("Service with this id not found")

        url_service = existing_service.url
        result = {"service_id": id}

    result.update(await checker.check_service(url_service))

    try:
        async with async_session() as session, session.begin():
            await service_check_repository.create(
                session,
                result["service_id"],
                result["is_up"],
                result["status_code"],
                result["response_time_ms"],
                result["error"],
            )
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise ServiceNotFoundError("Service not found") from exc

        raise

    return result


async def get_monitored_services():
    async with async_session() as session:
        return await service_repository.get_monitored_services(session)


async def get_service_history(
    id: int,
    query: ServiceCheckQuery,
) -> ServiceCheckHistoryResponse:
    async with async_session() as session:
        existing_service = await service_repository.get_by_id(session, id)

        if existing_service is None:
            raise ServiceNotFoundError("Service with this id not found")

        items, result_total = await service_check_repository.get_history(
            session,
            id,
            query.is_up,
            query.status_code,
            query.checked_from,
            query.checked_to,
            query.sort_order,
            query.limit,
            query.offset,
        )
        result_items = [ServiceCheckResponse.model_validate(item) for item in items]

        return ServiceCheckHistoryResponse(
            total=result_total,
            limit=query.limit,
            offset=query.offset,
            items=result_items,
        )


async def get_service_statistics(
    id: int, query: ServiceStatisticsQuery
) -> ServiceStatisticsResponse:
    async with async_session() as session:
        existing_service = await service_repository.get_by_id(session, id)

        if existing_service is None:
            raise ServiceNotFoundError("Service with this id not found")

        result = await service_check_repository.get_statistics(
            session,
            id,
            query.checked_from,
            query.checked_to,
        )

        total_checks = result["total_checks"]
        successful_checks = result["successful_checks"]
        if total_checks == 0:
            availability_percent = None
        else:
            availability_percent = (successful_checks / total_checks) * 100

        availability = AvailabilityStatistics(
            total_checks=result["total_checks"],
            successful_checks=result["successful_checks"],
            failed_checks=result["failed_checks"],
            availability_percent=availability_percent,
        )

        latency = LatencyStatistics(
            min_ms=result["min_ms"],
            max_ms=result["max_ms"],
            avg_ms=result["avg_ms"],
            p50_ms=result["p50_ms"],
            p95_ms=result["p95_ms"],
            p99_ms=result["p99_ms"],
        )
        return ServiceStatisticsResponse(
            service_id=id,
            checked_from=query.checked_from,
            checked_to=query.checked_to,
            availability=availability,
            latency=latency,
        )

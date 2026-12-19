from sqlalchemy.exc import IntegrityError

from app.database import async_session
from app.monitoring import checker
from app.repositories import service_check_repository, service_repository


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

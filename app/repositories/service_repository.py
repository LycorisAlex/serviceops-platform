from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.service import Service


async def get_by_url(session: AsyncSession, url: str) -> Service | None:
    stmt = select(Service).where(Service.url == url)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_by_id(session: AsyncSession, id: int) -> Service | None:
    result = await session.get(Service, id)
    return result


async def create(
    session: AsyncSession, name: str, url: str, monitoring_enabled: bool
) -> Service:
    stmt = (
        insert(Service)
        .values(name=name, url=url, monitoring_enabled=monitoring_enabled)
        .returning(Service)
    )
    result = await session.execute(stmt)
    return result.scalar_one()


async def get_all(session: AsyncSession) -> list[Service]:
    stmt = select(Service)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def update_by_id(
    session: AsyncSession, id: int, name: str, url: str, monitoring_enabled: bool
) -> Service | None:
    stmt = (
        update(Service)
        .where(Service.id == id)
        .values(name=name, url=url, monitoring_enabled=monitoring_enabled)
    ).returning(Service)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def delete_by_id(session: AsyncSession, id: int) -> Service | None:
    get_service = await session.get(Service, id)
    if get_service is None:
        return None
    await session.delete(get_service)
    await session.flush()
    return get_service


async def get_monitored_services(session: AsyncSession) -> list[Service]:
    stmt = select(Service).where(Service.monitoring_enabled.is_(True))
    result = await session.execute(stmt)
    return list(result.scalars().all())

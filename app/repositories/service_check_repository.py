from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.service_check import ServiceCheck


async def create(
    session: AsyncSession,
    service_id: int,
    is_up: bool,
    status_code: int | None,
    response_time_ms: float,
    error: str | None,
) -> ServiceCheck:
    stmt = (
        insert(ServiceCheck)
        .values(
            service_id=service_id,
            is_up=is_up,
            status_code=status_code,
            response_time_ms=response_time_ms,
            error=error,
        )
        .returning(ServiceCheck)
    )
    result = await session.execute(stmt)
    return result.scalar_one()

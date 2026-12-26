from datetime import datetime
from typing import Literal

from sqlalchemy import func, insert, select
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


async def get_history(
    session: AsyncSession,
    service_id: int,
    is_up: bool | None,
    status_code: int | None,
    checked_from: datetime | None,
    checked_to: datetime | None,
    sort_order: Literal["asc", "desc"],
    limit: int,
    offset: int,
) -> tuple[list[ServiceCheck], int]:
    conditions = [ServiceCheck.service_id == service_id]

    if is_up is not None:
        conditions.append(ServiceCheck.is_up == is_up)

    if status_code is not None:
        conditions.append(ServiceCheck.status_code == status_code)

    if checked_from is not None:
        conditions.append(ServiceCheck.checked_at >= checked_from)

    if checked_to is not None:
        conditions.append(ServiceCheck.checked_at <= checked_to)

    if sort_order == "asc":
        sorting = (ServiceCheck.checked_at.asc(), ServiceCheck.id.asc())
    else:
        sorting = (ServiceCheck.checked_at.desc(), ServiceCheck.id.desc())

    count_stmt = select(func.count()).select_from(ServiceCheck).where(*conditions)
    stmt = (
        select(ServiceCheck)
        .where(*conditions)
        .order_by(*sorting)
        .limit(limit)
        .offset(offset)
    )
    count_result = await session.execute(count_stmt)
    result = await session.execute(stmt)
    return list(result.scalars().all()), count_result.scalar_one()


async def get_statistics(
    session: AsyncSession,
    service_id: int,
    checked_from: datetime | None,
    checked_to: datetime | None,
) -> dict[str, int | float | None]:
    conditions = [ServiceCheck.service_id == service_id]
    if checked_from is not None:
        conditions.append(ServiceCheck.checked_at >= checked_from)

    if checked_to is not None:
        conditions.append(ServiceCheck.checked_at <= checked_to)

    stmt = (
        select(
            func.count().label("total_checks"),
            func.count()
            .filter(ServiceCheck.is_up.is_(True))
            .label("successful_checks"),
            func.count().filter(ServiceCheck.is_up.is_(False)).label("failed_checks"),
            func.min(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("min_ms"),
            func.max(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("max_ms"),
            func.avg(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("avg_ms"),
            func.percentile_cont(0.5)
            .within_group(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("p50_ms"),
            func.percentile_cont(0.95)
            .within_group(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("p95_ms"),
            func.percentile_cont(0.99)
            .within_group(ServiceCheck.response_time_ms)
            .filter(ServiceCheck.is_up.is_(True))
            .label("p99_ms"),
        )
        .select_from(ServiceCheck)
        .where(*conditions)
    )

    result = await session.execute(stmt)
    row = result.mappings().one()
    return dict(row)

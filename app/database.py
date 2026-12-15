from sqlalchemy import URL
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

connection_url = URL.create(
    drivername="postgresql+asyncpg",
    username=settings.db_user,
    password=settings.db_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)


class Base(DeclarativeBase):
    pass


engine = create_async_engine(connection_url, pool_pre_ping=True)

async_session = async_sessionmaker(engine, expire_on_commit=False)

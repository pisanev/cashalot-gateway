# Назначение:
#
# создание Async SQLAlchemy Engine
# создание AsyncSession
# получение сессии через Dependency Injection FastAPI
# базовый класс моделей (Base)
# функция проверки подключения к БД
# единая точка работы с PostgreSQL




from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

DATABASE_URL = (
    "postgresql+asyncpg://"
    "dilovod:cashalot@localhost/cashalot_gateway"
)

class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.
    """

    pass


engine: AsyncEngine = create_async_engine(
    settings.postgres_dsn,
    echo=False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)


SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency.
    """

    async with SessionLocal() as session:
        yield session


async def check_database_connection() -> bool:
    """
    Health check.
    """

    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))

        return True

    except Exception:
        return False


async def shutdown_database() -> None:
    """
    Graceful shutdown.
    """

    await engine.dispose()
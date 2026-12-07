from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings

engine = create_async_engine(settings.postgres_uri, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_postgresql() -> None:
    from app.models.task_model import Base
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_postgresql() -> None:
    await engine.dispose()


async def get_postgres_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session

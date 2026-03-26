from collections.abc import AsyncGenerator
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.database import create_engine, create_session_factory


@lru_cache
def get_settings() -> Settings:
    return Settings()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    settings = get_settings()
    engine = create_engine(settings)
    session_factory = create_session_factory(engine)
    async with session_factory() as session:
        yield session

from unittest.mock import AsyncMock, MagicMock, patch

import app.core.database as db_module
import pytest

from app.dependencies import get_db_session


@pytest.fixture(autouse=True)
def clear_dependency_caches():
    """Clear lru_cache state before and after each test for isolation."""
    for fn_name in ("get_engine", "get_session_factory"):
        fn = getattr(db_module, fn_name, None)
        if fn and hasattr(fn, "cache_clear"):
            fn.cache_clear()
    yield
    for fn_name in ("get_engine", "get_session_factory"):
        fn = getattr(db_module, fn_name, None)
        if fn and hasattr(fn, "cache_clear"):
            fn.cache_clear()


async def test_engine_is_not_recreated_per_session():
    """get_db_session must reuse the engine across calls, not recreate it each time."""
    mock_session = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=AsyncMock())
    mock_session.__aexit__ = AsyncMock(return_value=False)
    mock_factory = MagicMock(return_value=mock_session)
    mock_engine = MagicMock()

    with (
        patch(
            "app.core.database.create_async_engine", return_value=mock_engine
        ) as mock_ce,
        patch("app.core.database.async_sessionmaker", return_value=mock_factory),
    ):
        async for _ in get_db_session():
            pass
        async for _ in get_db_session():
            pass

    assert mock_ce.call_count == 1, (
        f"Engine was created {mock_ce.call_count} times; expected 1 (singleton)"
    )

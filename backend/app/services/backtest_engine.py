from collections.abc import AsyncGenerator

from app.models.strategy import StrategyConfig


async def run_backtest(
    config: StrategyConfig,
    data: str,
) -> AsyncGenerator[dict, None]:
    """Execute a backtest and stream events.

    Yields SSE-shaped dicts: {"type": "trade"|"progress"|"result", "content": ...}
    """
    raise NotImplementedError("Backtest engine not yet implemented")
    yield  # noqa: make this a generator

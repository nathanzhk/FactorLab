from collections.abc import AsyncGenerator

from app.models.strategy import StrategyRequest, StrategyConfig


async def parse_strategy(
    request: StrategyRequest,
    api_key: str,
    model: str,
) -> AsyncGenerator[dict, None]:
    """Parse natural language into a structured strategy.

    Yields SSE-shaped dicts: {"type": "thinking"|"result", "content": ...}
    """
    raise NotImplementedError("LLM service not yet implemented")
    yield  # noqa: make this a generator

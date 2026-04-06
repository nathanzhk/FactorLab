from collections.abc import AsyncGenerator

from app.models.backtest import BacktestResult


async def evaluate_backtest(
    result: BacktestResult,
    api_key: str,
    model: str,
) -> AsyncGenerator[dict, None]:
    """Evaluate backtest results and suggest optimizations.

    Yields SSE-shaped dicts: {"type": "thinking"|"suggestion", "content": ...}
    """
    raise NotImplementedError("LLM evaluator not yet implemented")
    yield  # noqa: make this a generator

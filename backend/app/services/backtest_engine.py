from __future__ import annotations

from collections.abc import AsyncGenerator

import pandas as pd
from services.decision_tree.evaluator import evaluate
from services.decision_tree.tree import ComparisonNode, DecisionTree, LogicalNode
from services.indicator import BaseIndicator, IndicatorPipeline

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


def extract_indicators(tree: DecisionTree) -> list[BaseIndicator]:
    result: list[BaseIndicator] = []

    def _walk(node: ComparisonNode | LogicalNode) -> None:
        if isinstance(node, ComparisonNode):
            result.append(node.indicator)
        else:
            for child in node.children:
                _walk(child)

    _walk(tree.root)
    return result


def backtest(
    tree: DecisionTree,
    df: pd.DataFrame,
    result_col: str = "decision_tree_result",
    log_col: str = "decision_log",
) -> pd.DataFrame:
    indicators = extract_indicators(tree)
    df = IndicatorPipeline(indicators).apply(df)
    return evaluate(tree, df, result_col, log_col)

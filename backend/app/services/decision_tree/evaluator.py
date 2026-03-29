from __future__ import annotations

from typing import Any

import pandas as pd
from services.decision_tree.logging import DecisionLogNode, DecisionResult
from services.decision_tree.tree import (
    COMPARISON_OPERATORS,
    ComparisonOperator,
    DecisionTree,
    DecisionTreeNode,
)
from services.indicator import BaseIndicator, IndicatorPipeline


def compare(left: Any, operator: ComparisonOperator, right: int | float) -> bool:
    if operator == "<":
        return left < right
    if operator == "<=":
        return left <= right
    if operator == ">":
        return left > right
    if operator == ">=":
        return left >= right
    if operator == "==":
        return left == right
    if operator == "!=":
        return left != right
    raise ValueError(f"unsupported operator: {operator}")


def _build_log_node(
    node: DecisionTreeNode,
    result: DecisionResult,
    children: list[DecisionLogNode] | None = None,
) -> DecisionLogNode:
    return DecisionLogNode(
        node_id=node.id,
        result=result,
        children=children,
    )


def _build_skip_log(node: DecisionTreeNode) -> DecisionLogNode:
    children = None
    if node.children is not None:
        children = [_build_skip_log(child) for child in node.children]

    return _build_log_node(node, DecisionResult.SKIPPED, children)


def _evaluate_comparison_node(
    node: DecisionTreeNode,
    row: pd.Series,
) -> tuple[bool, DecisionLogNode]:
    if node.indicator_col not in row.index:
        raise ValueError(f"indicator_col '{node.indicator_col}' not found in row")

    result = compare(
        row[node.indicator_col],
        node.operator,  # type: ignore[arg-type]
        node.threshold,  # type: ignore[arg-type]
    )
    log_result = DecisionResult.TRUE if result else DecisionResult.FALSE
    return result, _build_log_node(node, log_result)


def _evaluate_and_node(
    node: DecisionTreeNode,
    row: pd.Series,
) -> tuple[bool, DecisionLogNode]:
    child_logs: list[DecisionLogNode] = []
    children = node.children  # guaranteed non-empty by validator

    for index, child in enumerate(children):
        child_result, child_log = evaluate_row(child, row)
        child_logs.append(child_log)
        if not child_result:
            child_logs.extend(
                _build_skip_log(remaining_child)
                for remaining_child in children[index + 1 :]
            )
            return False, _build_log_node(node, DecisionResult.FALSE, child_logs)

    return True, _build_log_node(node, DecisionResult.TRUE, child_logs)


def _evaluate_or_node(
    node: DecisionTreeNode,
    row: pd.Series,
) -> tuple[bool, DecisionLogNode]:
    child_logs: list[DecisionLogNode] = []
    children = node.children  # guaranteed non-empty by validator

    for index, child in enumerate(children):
        child_result, child_log = evaluate_row(child, row)
        child_logs.append(child_log)
        if child_result:
            child_logs.extend(
                _build_skip_log(remaining_child)
                for remaining_child in children[index + 1 :]
            )
            return True, _build_log_node(node, DecisionResult.TRUE, child_logs)

    return False, _build_log_node(node, DecisionResult.FALSE, child_logs)


def evaluate_row(
    node: DecisionTreeNode,
    row: pd.Series,
) -> tuple[bool, DecisionLogNode]:
    if node.operator in COMPARISON_OPERATORS:
        return _evaluate_comparison_node(node, row)

    if node.operator == "AND":
        return _evaluate_and_node(node, row)

    return _evaluate_or_node(node, row)


def extract_indicators(tree: DecisionTree) -> list[BaseIndicator]:
    result: list[BaseIndicator] = []

    def _walk(node: DecisionTreeNode) -> None:
        if node.indicator is not None:
            result.append(node.indicator)
        for child in node.children or []:
            _walk(child)

    _walk(tree.root)
    return result


def evaluate_dataframe(
    tree: DecisionTree,
    df: pd.DataFrame,
    result_col: str = "decision_tree_result",
    log_col: str = "decision_log",
) -> pd.DataFrame:
    result_df = df.copy()
    evaluation_results = result_df.apply(
        lambda row: evaluate_row(tree.root, row),
        axis=1,
    ).tolist()
    result_df[result_col] = [result for result, _ in evaluation_results]
    result_df[log_col] = [log.model_dump() for _, log in evaluation_results]
    return result_df


def evaluate(
    tree: DecisionTree,
    df: pd.DataFrame,
    result_col: str = "decision_tree_result",
    log_col: str = "decision_log",
) -> pd.DataFrame:
    indicators = extract_indicators(tree)
    df = IndicatorPipeline(indicators).apply(df)
    return evaluate_dataframe(tree, df, result_col, log_col)

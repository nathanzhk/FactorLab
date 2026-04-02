from __future__ import annotations

from services.agent.registry import CLASS_NAME_TO_KEY, create_indicator
from services.decision_tree.tree import ComparisonNode, DecisionTree, LogicalNode


def dict_to_decision_tree(tree_dict: dict) -> DecisionTree:
    """Convert the agent's finalized dict into a DecisionTree with real indicator instances."""
    root_dict = tree_dict.get("root", tree_dict)
    return DecisionTree(root=_convert_node(root_dict))


def _convert_node(node: dict) -> ComparisonNode | LogicalNode:
    if "indicator" in node:
        ind = node["indicator"]
        class_name = ind["type"]
        key = CLASS_NAME_TO_KEY.get(class_name)
        if key is None:
            raise ValueError(f"Unknown indicator class '{class_name}'")
        indicator = create_indicator(key, ind.get("params", {}))
        return ComparisonNode(
            operator=node["operator"],
            indicator=indicator,
            output=node["output"],
            threshold=node["threshold"],
        )

    if "children" in node:
        return LogicalNode(
            operator=node["operator"],
            children=[_convert_node(child) for child in node["children"]],
        )

    raise ValueError(f"Node is neither comparison nor logical: {node}")

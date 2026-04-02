import json
from typing import Any
from uuid import uuid4

from langchain_core.tools import tool

from services.agent.registry import (
    INDICATOR_CATEGORIES,
    INDICATOR_REGISTRY,
    create_indicator,
)


def _find_node(tree: dict, node_id: str) -> dict | None:
    """Find a node in the tree by ID."""
    if tree.get("id") == node_id:
        return tree
    for child in tree.get("children", []):
        found = _find_node(child, node_id)
        if found:
            return found
    return None


def _remove_node(tree: dict, node_id: str) -> dict | None:
    """Remove a node by ID. Returns the modified tree, or None if root was removed."""
    if tree.get("id") == node_id:
        return None
    if "children" in tree:
        tree["children"] = [
            child for child in tree["children"]
            if child.get("id") != node_id
        ]
        for child in tree["children"]:
            _remove_node(child, node_id)
        if not tree["children"]:
            return None
    return tree


def tree_to_readable(tree: dict | None, indent: int = 0) -> str:
    """Convert a strategy tree dict to a human-readable string."""
    if tree is None:
        return "(empty strategy)"

    prefix = "  " * indent
    op = tree.get("operator", "")

    if "indicator" in tree:
        ind = tree["indicator"]
        params_str = ", ".join(f"{k}={v}" for k, v in ind.get("params", {}).items())
        return (
            f"{prefix}[{tree.get('id', '?')[:8]}] "
            f"{ind['type']}({params_str}) .{tree['output']} "
            f"{op} {tree['threshold']}"
        )

    children_str = "\n".join(
        tree_to_readable(child, indent + 1) for child in tree.get("children", [])
    )
    return f"{prefix}[{tree.get('id', '?')[:8]}] {op}:\n{children_str}"


@tool
def list_indicators(category: str = "") -> str:
    """List available technical indicators. Optionally filter by category: trend, momentum, volatility, volume."""
    if category and category in INDICATOR_CATEGORIES:
        keys = INDICATOR_CATEGORIES[category]
        lines = [f"**{category.title()} Indicators:**"]
    else:
        keys = list(INDICATOR_REGISTRY.keys())
        lines = ["**All Available Indicators:**"]

    for key in keys:
        cls = INDICATOR_REGISTRY[key]
        indicator = cls() if _has_no_required_params(cls) else None
        desc = indicator.description().split("\n")[0] if indicator else cls.__name__
        lines.append(f"- **{key}** ({cls.__name__}): {desc}")

    if not category:
        lines.append("\nCategories: trend, momentum, volatility, volume")

    return "\n".join(lines)


@tool
def get_indicator_detail(indicator_type: str) -> str:
    """Get detailed description, parameters, and outputs for a specific indicator.

    Args:
        indicator_type: The indicator key (e.g., 'RSI', 'MACD', 'BollingerBands')
    """
    if indicator_type not in INDICATOR_REGISTRY:
        return f"Unknown indicator '{indicator_type}'. Available: {', '.join(INDICATOR_REGISTRY.keys())}"

    cls = INDICATOR_REGISTRY[indicator_type]
    import inspect

    sig = inspect.signature(cls.__init__)
    params_info: list[str] = []
    for name, param in sig.parameters.items():
        if name == "self":
            continue
        default = param.default if param.default is not inspect.Parameter.empty else "required"
        params_info.append(f"  - {name}: default={default}")

    indicator = cls() if _has_no_required_params(cls) else None
    desc = indicator.description() if indicator else "Instantiate with params to see description."
    outputs = list(indicator.outputs) if indicator else ["(depends on params)"]

    return (
        f"**{indicator_type}** ({cls.__name__})\n\n"
        f"Parameters:\n" + "\n".join(params_info) + "\n\n"
        f"Outputs: {', '.join(outputs)}\n\n"
        f"Description:\n{desc}"
    )


@tool
def add_condition(
    indicator_type: str,
    operator: str,
    threshold: float,
    params: dict[str, Any] | None = None,
    output: str | None = None,
    strategy_tree: dict | None = None,
) -> str:
    """Add a comparison condition to the strategy. Creates indicator with given params, compares its output against threshold.

    Args:
        indicator_type: The indicator key (e.g., 'RSI', 'MACD', 'BollingerBands')
        operator: Comparison operator: <, <=, >, >=, ==, !=
        threshold: The threshold value to compare against
        params: Indicator parameters as dict (e.g., {"period": 14}). Uses defaults if omitted.
        output: Which output to compare (e.g., 'rsi_14'). Auto-selected if indicator has single output.
        strategy_tree: Current strategy tree (injected by system, do not provide).
    """
    valid_ops = {"<", "<=", ">", ">=", "==", "!="}
    if operator not in valid_ops:
        return f"Invalid operator '{operator}'. Must be one of: {', '.join(valid_ops)}"

    try:
        indicator = create_indicator(indicator_type, params or {})
    except (ValueError, TypeError) as e:
        return f"Error creating indicator: {e}"

    if output is None:
        if len(indicator.outputs) == 1:
            output = indicator.outputs[0]
        else:
            return (
                f"Indicator {indicator_type} has multiple outputs: {list(indicator.outputs)}. "
                f"Please specify which output to use."
            )
    elif output not in indicator.outputs:
        return f"Invalid output '{output}'. Must be one of: {list(indicator.outputs)}"

    node = {
        "id": uuid4().hex,
        "operator": operator,
        "indicator": {
            "type": type(indicator).__name__,
            "params": params or {},
        },
        "output": output,
        "threshold": threshold,
    }

    if strategy_tree is None:
        new_tree = node
    elif "indicator" in strategy_tree:
        new_tree = {
            "id": uuid4().hex,
            "operator": "AND",
            "children": [strategy_tree, node],
        }
    elif "children" in strategy_tree and strategy_tree.get("operator") == "AND":
        strategy_tree["children"].append(node)
        new_tree = strategy_tree
    else:
        new_tree = {
            "id": uuid4().hex,
            "operator": "AND",
            "children": [strategy_tree, node],
        }

    return json.dumps({"__strategy_update__": True, "tree": new_tree})


@tool
def combine_conditions(
    logical_operator: str,
    node_ids: list[str],
    strategy_tree: dict | None = None,
) -> str:
    """Combine existing conditions with AND/OR. Wraps the specified nodes in a new logical group.

    Args:
        logical_operator: 'AND' or 'OR'
        node_ids: List of node IDs to combine (at least 2)
        strategy_tree: Current strategy tree (injected by system, do not provide).
    """
    if logical_operator not in ("AND", "OR"):
        return f"Invalid operator '{logical_operator}'. Must be 'AND' or 'OR'."
    if len(node_ids) < 2:
        return "Need at least 2 node IDs to combine."
    if strategy_tree is None:
        return "No strategy exists yet. Add conditions first."

    nodes: list[dict] = []
    for nid in node_ids:
        node = _find_node(strategy_tree, nid)
        if node is None:
            return f"Node '{nid}' not found in strategy."
        nodes.append(node)

    for nid in node_ids:
        strategy_tree = _remove_node(strategy_tree, nid)

    new_group = {
        "id": uuid4().hex,
        "operator": logical_operator,
        "children": nodes,
    }

    if strategy_tree is None:
        new_tree = new_group
    elif "children" in strategy_tree:
        strategy_tree["children"].append(new_group)
        new_tree = strategy_tree
    else:
        new_tree = {
            "id": uuid4().hex,
            "operator": "AND",
            "children": [strategy_tree, new_group],
        }

    return json.dumps({"__strategy_update__": True, "tree": new_tree})


@tool
def remove_condition(
    node_id: str,
    strategy_tree: dict | None = None,
) -> str:
    """Remove a condition from the strategy by its node ID.

    Args:
        node_id: The ID of the node to remove (shown in show_strategy output)
        strategy_tree: Current strategy tree (injected by system, do not provide).
    """
    if strategy_tree is None:
        return "No strategy exists yet."

    if strategy_tree.get("id") == node_id:
        return json.dumps({"__strategy_update__": True, "tree": None})

    result = _remove_node(strategy_tree, node_id)
    if result is None:
        return json.dumps({"__strategy_update__": True, "tree": None})

    return json.dumps({"__strategy_update__": True, "tree": result})


@tool
def modify_condition(
    node_id: str,
    operator: str | None = None,
    threshold: float | None = None,
    params: dict[str, Any] | None = None,
    strategy_tree: dict | None = None,
) -> str:
    """Modify an existing comparison condition's operator, threshold, or indicator params.

    Args:
        node_id: The ID of the node to modify
        operator: New comparison operator (optional)
        threshold: New threshold value (optional)
        params: New indicator params - indicator will be re-created with these (optional)
        strategy_tree: Current strategy tree (injected by system, do not provide).
    """
    if strategy_tree is None:
        return "No strategy exists yet."

    node = _find_node(strategy_tree, node_id)
    if node is None:
        return f"Node '{node_id}' not found."
    if "indicator" not in node:
        return "Can only modify comparison nodes, not logical nodes."

    if operator is not None:
        valid_ops = {"<", "<=", ">", ">=", "==", "!="}
        if operator not in valid_ops:
            return f"Invalid operator '{operator}'. Must be one of: {', '.join(valid_ops)}"
        node["operator"] = operator

    if threshold is not None:
        node["threshold"] = threshold

    if params is not None:
        from services.agent.registry import CLASS_NAME_TO_KEY

        ind_class_name = node["indicator"]["type"]
        key = CLASS_NAME_TO_KEY.get(ind_class_name)
        if key is None:
            return f"Unknown indicator class '{ind_class_name}'."
        try:
            indicator = create_indicator(key, params)
        except (ValueError, TypeError) as e:
            return f"Error re-creating indicator: {e}"
        node["indicator"]["params"] = params
        if node["output"] not in indicator.outputs:
            if len(indicator.outputs) == 1:
                node["output"] = indicator.outputs[0]
            else:
                return (
                    f"Output '{node['output']}' no longer valid. "
                    f"Available: {list(indicator.outputs)}. Please also set the output."
                )

    return json.dumps({"__strategy_update__": True, "tree": strategy_tree})


@tool
def switch_side(side: str) -> str:
    """Switch to building the buy or sell strategy tree.

    Args:
        side: Which side to switch to: 'buy' or 'sell'
    """
    if side not in ("buy", "sell"):
        return f"Invalid side '{side}'. Must be 'buy' or 'sell'."
    return json.dumps({"__side_switch__": True, "side": side})


@tool
def show_strategy(
    buy_tree: dict | None = None,
    sell_tree: dict | None = None,
    active_side: str = "buy",
) -> str:
    """Show the current buy and sell strategy trees.

    Args:
        buy_tree: Current buy strategy tree (injected by system, do not provide).
        sell_tree: Current sell strategy tree (injected by system, do not provide).
        active_side: Currently active side (injected by system, do not provide).
    """
    lines = [
        f"Active side: {active_side.upper()}",
        "",
        "Buy Strategy:",
        tree_to_readable(buy_tree),
        "",
        "Sell Strategy:",
        tree_to_readable(sell_tree),
    ]
    return "\n".join(lines)


@tool
def finalize_strategy(
    buy_tree: dict | None = None,
    sell_tree: dict | None = None,
) -> str:
    """Validate and finalize both buy and sell strategy trees. Returns the complete DecisionTree JSON.

    Args:
        buy_tree: Current buy strategy tree (injected by system, do not provide).
        sell_tree: Current sell strategy tree (injected by system, do not provide).
    """
    if buy_tree is None:
        return "No buy strategy defined. Add buy conditions first."
    if sell_tree is None:
        return "No sell strategy defined. Switch to 'sell' side and add sell conditions."

    def _validate_node(node: dict) -> str | None:
        if "indicator" in node:
            for field in ("operator", "output", "threshold"):
                if field not in node:
                    return f"Comparison node missing '{field}'"
            ind = node["indicator"]
            if "type" not in ind:
                return "Indicator missing 'type'"
            from services.agent.registry import CLASS_NAME_TO_KEY
            if ind["type"] not in CLASS_NAME_TO_KEY:
                return f"Unknown indicator type '{ind['type']}'"
            try:
                key = CLASS_NAME_TO_KEY[ind["type"]]
                indicator = create_indicator(key, ind.get("params", {}))
                if node["output"] not in indicator.outputs:
                    return f"Invalid output '{node['output']}' for {ind['type']}"
            except Exception as e:
                return f"Invalid indicator config: {e}"
        elif "children" in node:
            if node.get("operator") not in ("AND", "OR"):
                return f"Invalid logical operator '{node.get('operator')}'"
            if not node["children"]:
                return "Logical node has no children"
            for child in node["children"]:
                err = _validate_node(child)
                if err:
                    return err
        else:
            return "Node is neither comparison nor logical"
        return None

    for label, tree in [("Buy", buy_tree), ("Sell", sell_tree)]:
        error = _validate_node(tree)
        if error:
            return f"{label} tree validation error: {error}"

    return json.dumps({
        "__strategy_finalized__": True,
        "buy_tree": {"root": _strip_ids(buy_tree)},
        "sell_tree": {"root": _strip_ids(sell_tree)},
    })


def _strip_ids(node: dict) -> dict:
    """Remove the 'id' field from nodes for final output."""
    result = {k: v for k, v in node.items() if k != "id"}
    if "children" in result:
        result["children"] = [_strip_ids(c) for c in result["children"]]
    return result


def _has_no_required_params(cls: type) -> bool:
    import inspect
    sig = inspect.signature(cls.__init__)
    return all(
        p.default is not inspect.Parameter.empty
        for name, p in sig.parameters.items()
        if name != "self"
    )


ALL_TOOLS = [
    list_indicators,
    get_indicator_detail,
    add_condition,
    combine_conditions,
    remove_condition,
    modify_condition,
    switch_side,
    show_strategy,
    finalize_strategy,
]

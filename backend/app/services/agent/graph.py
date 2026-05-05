import json
from collections.abc import AsyncGenerator
from typing import Any
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from app.config import settings
from app.core.constants import SSEEventType
from services.agent.prompts import build_system_prompt
from services.agent.state import StrategyBuilderState
from services.agent.tools import ALL_TOOLS

checkpointer = MemorySaver()

_sessions: dict[str, dict[str, Any]] = {}

# Tools that receive both trees instead of the active side's tree
_BOTH_TREES_TOOLS = {"finalize_strategy", "show_strategy"}


def create_session() -> str:
    """Create a new agent session and return its ID."""
    session_id = uuid4().hex
    _sessions[session_id] = {
        "buy_tree": None,
        "sell_tree": None,
        "active_side": "buy",
    }
    return session_id


def get_session(session_id: str) -> dict[str, Any] | None:
    """Get session metadata."""
    return _sessions.get(session_id)


def _build_graph() -> StateGraph:
    """Build the LangGraph StateGraph for the strategy builder agent."""

    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        streaming=True,
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    async def agent_node(state: StrategyBuilderState) -> dict:
        system_prompt = build_system_prompt(
            state.get("buy_tree"),
            state.get("sell_tree"),
            state.get("active_side", "buy"),
        )
        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    async def tool_node(state: StrategyBuilderState) -> dict:
        last_message: AIMessage = state["messages"][-1]
        tool_map = {t.name: t for t in ALL_TOOLS}
        results: list[ToolMessage] = []

        active_side = state.get("active_side", "buy")
        buy_tree = state.get("buy_tree")
        sell_tree = state.get("sell_tree")
        active_tree = buy_tree if active_side == "buy" else sell_tree

        for tool_call in last_message.tool_calls:
            tool_fn = tool_map[tool_call["name"]]
            args = dict(tool_call["args"])
            param_names = _get_tool_param_names(tool_fn)

            if tool_call["name"] in _BOTH_TREES_TOOLS:
                if "buy_tree" in param_names:
                    args["buy_tree"] = buy_tree
                if "sell_tree" in param_names:
                    args["sell_tree"] = sell_tree
                if "active_side" in param_names:
                    args["active_side"] = active_side
            elif "strategy_tree" in param_names:
                args["strategy_tree"] = active_tree

            result = tool_fn.invoke(args)

            if isinstance(result, str) and "__side_switch__" in result:
                parsed = json.loads(result)
                active_side = parsed["side"]
                active_tree = buy_tree if active_side == "buy" else sell_tree
                result = f"Switched to {active_side.upper()} side."

            elif isinstance(result, str) and "__strategy_update__" in result:
                parsed = json.loads(result)
                active_tree = parsed["tree"]
                if active_side == "buy":
                    buy_tree = active_tree
                else:
                    sell_tree = active_tree
                result = (
                    f"{active_side.upper()} strategy updated.\n"
                    f"{_format_tree_for_tool_message(active_tree)}"
                )

            elif isinstance(result, str) and "__strategy_finalized__" in result:
                parsed = json.loads(result)
                buy_tree = parsed["buy_tree"]
                sell_tree = parsed["sell_tree"]
                result = (
                    f"Strategy finalized!\n"
                    f"Buy tree:\n```json\n{json.dumps(parsed['buy_tree'], indent=2)}\n```\n"
                    f"Sell tree:\n```json\n{json.dumps(parsed['sell_tree'], indent=2)}\n```"
                )

            results.append(
                ToolMessage(content=result, tool_call_id=tool_call["id"])
            )

        return {
            "messages": results,
            "buy_tree": buy_tree,
            "sell_tree": sell_tree,
            "active_side": active_side,
        }

    def should_continue(state: StrategyBuilderState) -> str:
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return END

    graph = StateGraph(StrategyBuilderState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph


def _get_tool_param_names(tool_fn: Any) -> set[str]:
    import inspect
    sig = inspect.signature(tool_fn.func)
    return set(sig.parameters.keys())


def _format_tree_for_tool_message(tree: dict | None) -> str:
    from services.agent.tools import tree_to_readable
    return tree_to_readable(tree)


_compiled_graph = _build_graph().compile(checkpointer=checkpointer)


def _sync_session(session_id: str, snapshot_values: dict) -> None:
    """Sync graph state back to the session dict."""
    session = _sessions.setdefault(session_id, {})
    for key in ("buy_tree", "sell_tree", "active_side"):
        if key in snapshot_values:
            session[key] = snapshot_values[key]


async def stream_agent_response(
    session_id: str, user_text: str
) -> AsyncGenerator[dict, None]:
    """Stream agent response as SSE events.

    Yields dicts with {"type": SSEEventType, "content": str}.
    """
    config = {"configurable": {"thread_id": session_id}}
    input_state: dict[str, Any] = {"messages": [HumanMessage(content=user_text)]}

    # Track trees locally so we can emit real-time SSE updates.
    # We cannot rely on aget_state() inside on_tool_end because the
    # tool_node hasn't returned yet and the checkpoint is stale.
    buy_tree: dict | None = None
    sell_tree: dict | None = None
    active_side = "buy"

    if session_id in _sessions:
        sess = _sessions[session_id]
        buy_tree = sess.get("buy_tree")
        sell_tree = sess.get("sell_tree")
        active_side = sess.get("active_side", "buy")
        input_state["buy_tree"] = buy_tree
        input_state["sell_tree"] = sell_tree
        input_state["active_side"] = active_side

    async for event in _compiled_graph.astream_events(
        input_state, config, version="v2"
    ):
        kind = event["event"]

        if kind == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            if hasattr(chunk, "content") and chunk.content:
                yield {
                    "type": SSEEventType.MESSAGE,
                    "content": chunk.content,
                }

        elif kind == "on_tool_start":
            yield {
                "type": SSEEventType.THINKING,
                "content": f"Using tool: {event['name']}",
            }

        elif kind == "on_tool_end":
            output = event["data"].get("output", "")
            if not isinstance(output, str):
                continue

            tree_changed = False

            if "__strategy_update__" in output:
                parsed = json.loads(output)
                if active_side == "buy":
                    buy_tree = parsed["tree"]
                else:
                    sell_tree = parsed["tree"]
                tree_changed = True
            elif "__strategy_finalized__" in output:
                parsed = json.loads(output)
                buy_tree = parsed["buy_tree"]
                sell_tree = parsed["sell_tree"]
                tree_changed = True
            elif "__side_switch__" in output:
                parsed = json.loads(output)
                active_side = parsed["side"]
                tree_changed = True

            if tree_changed:
                yield {
                    "type": SSEEventType.STRATEGY_UPDATE,
                    "content": json.dumps({
                        "buy_tree": buy_tree,
                        "sell_tree": sell_tree,
                        "active_side": active_side,
                    }),
                }

    snapshot = await _compiled_graph.aget_state(config)
    _sync_session(session_id, snapshot.values)


async def get_first_user_message(session_id: str) -> str:
    """Extract the first human message from a session's LangGraph checkpointer."""
    config = {"configurable": {"thread_id": session_id}}
    try:
        snapshot = await _compiled_graph.aget_state(config)
        messages = snapshot.values.get("messages", [])
        for msg in messages:
            if isinstance(msg, HumanMessage):
                content = msg.content
                if len(content) > 200:
                    content = content[:200] + "..."
                return content
    except Exception:
        pass
    return "Untitled strategy"


async def get_current_state(session_id: str) -> dict:
    """Get the current state for a session."""
    config = {"configurable": {"thread_id": session_id}}
    try:
        snapshot = await _compiled_graph.aget_state(config)
        messages = snapshot.values.get("messages", [])
        return {
            "buy_tree": snapshot.values.get("buy_tree"),
            "sell_tree": snapshot.values.get("sell_tree"),
            "active_side": snapshot.values.get("active_side", "buy"),
            "message_count": len(messages),
        }
    except Exception:
        sess = _sessions.get(session_id, {})
        return {
            "buy_tree": sess.get("buy_tree"),
            "sell_tree": sess.get("sell_tree"),
            "active_side": sess.get("active_side", "buy"),
            "message_count": 0,
        }

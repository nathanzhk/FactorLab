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


def create_session() -> str:
    """Create a new agent session and return its ID."""
    session_id = uuid4().hex
    _sessions[session_id] = {"strategy_tree": None}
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
        system_prompt = build_system_prompt(state.get("strategy_tree"))
        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    async def tool_node(state: StrategyBuilderState) -> dict:
        last_message: AIMessage = state["messages"][-1]
        tool_map = {t.name: t for t in ALL_TOOLS}
        results: list[ToolMessage] = []
        new_tree = state.get("strategy_tree")

        for tool_call in last_message.tool_calls:
            tool_fn = tool_map[tool_call["name"]]
            args = dict(tool_call["args"])

            if "strategy_tree" in _get_tool_param_names(tool_fn):
                args["strategy_tree"] = new_tree

            result = tool_fn.invoke(args)

            if isinstance(result, str) and "__strategy_update__" in result:
                parsed = json.loads(result)
                new_tree = parsed["tree"]
                result = f"Strategy updated.\n{_format_tree_for_tool_message(new_tree)}"
            elif isinstance(result, str) and "__strategy_finalized__" in result:
                parsed = json.loads(result)
                new_tree = parsed["tree"]
                result = f"Strategy finalized!\n```json\n{json.dumps(parsed['tree'], indent=2)}\n```"

            results.append(
                ToolMessage(content=result, tool_call_id=tool_call["id"])
            )

        return {"messages": results, "strategy_tree": new_tree}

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
    from services.agent.tools import _tree_to_readable
    return _tree_to_readable(tree)


_compiled_graph = _build_graph().compile(checkpointer=checkpointer)


async def stream_agent_response(
    session_id: str, user_text: str
) -> AsyncGenerator[dict, None]:
    """Stream agent response as SSE events.

    Yields dicts with {"type": SSEEventType, "content": str}.
    """
    config = {"configurable": {"thread_id": session_id}}
    input_state = {"messages": [HumanMessage(content=user_text)]}

    if session_id in _sessions:
        input_state["strategy_tree"] = _sessions[session_id].get("strategy_tree")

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
            if isinstance(output, str) and "Strategy updated" in output:
                snapshot = await _compiled_graph.aget_state(config)
                tree = snapshot.values.get("strategy_tree")
                if tree is not None:
                    _sessions.setdefault(session_id, {})["strategy_tree"] = tree
                    yield {
                        "type": SSEEventType.STRATEGY_UPDATE,
                        "content": json.dumps(tree),
                    }
            elif isinstance(output, str) and "Strategy finalized" in output:
                snapshot = await _compiled_graph.aget_state(config)
                tree = snapshot.values.get("strategy_tree")
                if tree is not None:
                    _sessions.setdefault(session_id, {})["strategy_tree"] = tree
                    yield {
                        "type": SSEEventType.STRATEGY_UPDATE,
                        "content": json.dumps(tree),
                    }

    snapshot = await _compiled_graph.aget_state(config)
    final_tree = snapshot.values.get("strategy_tree")
    if final_tree is not None and session_id in _sessions:
        _sessions[session_id]["strategy_tree"] = final_tree


async def get_current_state(session_id: str) -> dict:
    """Get the current state for a session."""
    config = {"configurable": {"thread_id": session_id}}
    try:
        snapshot = await _compiled_graph.aget_state(config)
        tree = snapshot.values.get("strategy_tree")
        messages = snapshot.values.get("messages", [])
        return {
            "strategy_tree": tree,
            "message_count": len(messages),
        }
    except Exception:
        return {
            "strategy_tree": _sessions.get(session_id, {}).get("strategy_tree"),
            "message_count": 0,
        }

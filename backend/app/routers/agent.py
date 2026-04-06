import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_async_session
from app.models.strategy import StrategyOut, StrategyTable
from services.agent.converter import dict_to_decision_tree
from services.agent.graph import (
    create_session,
    get_current_state,
    get_session,
    stream_agent_response,
    get_first_user_message,
)

router = APIRouter(prefix="/api/agent", tags=["agent"])


class ChatStartResponse(BaseModel):
    session_id: str


class ChatMessage(BaseModel):
    text: str


class SessionStateResponse(BaseModel):
    buy_tree: dict | None
    sell_tree: dict | None
    active_side: str
    message_count: int


@router.post("/chat/start")
async def start_chat() -> ChatStartResponse:
    """Create a new strategy builder chat session."""
    session_id = create_session()
    return ChatStartResponse(session_id=session_id)


@router.post("/chat/{session_id}")
async def chat(session_id: str, message: ChatMessage) -> StreamingResponse:
    """Send a message to the strategy builder agent. Returns SSE stream."""
    if get_session(session_id) is None:
        raise HTTPException(status_code=404, detail="Session not found")

    async def event_stream():
        async for event in stream_agent_response(session_id, message.text):
            data = json.dumps({"type": event["type"], "content": event["content"]})
            yield f"data: {data}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/chat/{session_id}/state")
async def get_state(session_id: str) -> SessionStateResponse:
    """Get the current state of a chat session."""
    if get_session(session_id) is None:
        raise HTTPException(status_code=404, detail="Session not found")

    state = await get_current_state(session_id)
    return SessionStateResponse(
        buy_tree=state["buy_tree"],
        sell_tree=state["sell_tree"],
        active_side=state["active_side"],
        message_count=state["message_count"],
    )


@router.post("/chat/{session_id}/finalize")
async def finalize(
    session_id: str,
    db: AsyncSession = Depends(get_async_session),
) -> StrategyOut:
    """Finalize the current strategy, persist to DB, and return it."""
    session_meta = get_session(session_id)
    if session_meta is None:
        raise HTTPException(status_code=404, detail="Session not found")

    buy_tree_dict = session_meta.get("buy_tree")
    sell_tree_dict = session_meta.get("sell_tree")

    if buy_tree_dict is None:
        raise HTTPException(status_code=400, detail="No buy strategy defined")
    if sell_tree_dict is None:
        raise HTTPException(status_code=400, detail="No sell strategy defined")

    # Validate that the dicts convert to proper DecisionTree objects
    try:
        dict_to_decision_tree(buy_tree_dict)
        dict_to_decision_tree(sell_tree_dict)
    except (ValueError, TypeError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid strategy tree: {e}")

    # Wrap trees with "root" key if not already present
    buy_config = buy_tree_dict if "root" in buy_tree_dict else {"root": buy_tree_dict}
    sell_config = sell_tree_dict if "root" in sell_tree_dict else {"root": sell_tree_dict}

    # Extract user_text from first human message in the LangGraph checkpointer
    user_text = await get_first_user_message(session_id)

    # Persist to DB
    row = StrategyTable(
        user_text=user_text,
        buy_tree_json=json.dumps(buy_config),
        sell_tree_json=json.dumps(sell_config),
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)

    return row.to_strategy_out()

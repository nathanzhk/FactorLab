import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import SSEEventType
from app.dependencies import get_db_session
from app.models.strategy import Strategy
from services.agent.graph import (
    create_session,
    get_current_state,
    get_session,
    stream_agent_response,
)

router = APIRouter(prefix="/api/agent", tags=["agent"])


class ChatStartResponse(BaseModel):
    session_id: str


class ChatMessage(BaseModel):
    text: str


class SessionStateResponse(BaseModel):
    strategy_tree: dict | None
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
        strategy_tree=state["strategy_tree"],
        message_count=state["message_count"],
    )


@router.post("/chat/{session_id}/finalize")
async def finalize(
    session_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> Strategy:
    """Finalize the current strategy and save it to the database."""
    session_meta = get_session(session_id)
    if session_meta is None:
        raise HTTPException(status_code=404, detail="Session not found")

    tree = session_meta.get("strategy_tree")
    if tree is None:
        raise HTTPException(status_code=400, detail="No strategy to finalize")

    # The tree at this point should be {"root": ...} if finalize_strategy tool was used,
    # otherwise wrap it
    if "root" not in tree:
        tree = {"root": tree}

    strategy = Strategy(
        user_text="Built via agent chat",
        parsed_config=tree,
    )
    session.add(strategy)
    await session.commit()
    await session.refresh(strategy)
    return strategy

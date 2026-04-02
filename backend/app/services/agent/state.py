from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class StrategyBuilderState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    buy_tree: dict | None
    sell_tree: dict | None
    active_side: str  # "buy" or "sell"

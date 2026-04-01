from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class StrategyBuilderState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    strategy_tree: dict | None

from enum import Enum

from pydantic import BaseModel


class DecisionResult(str, Enum):
    TRUE = "true"
    FALSE = "false"
    SKIPPED = "skipped"


class DecisionLogNode(BaseModel):
    node_id: str
    result: DecisionResult
    children: list["DecisionLogNode"] | None = None

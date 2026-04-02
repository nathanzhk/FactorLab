from __future__ import annotations

from typing import Literal, Self
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator
from services.indicator import BaseIndicator

ComparisonOperator = Literal["<", "<=", ">", ">=", "==", "!="]
LogicalOperator = Literal["AND", "OR"]


class ComparisonNode(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str = Field(default_factory=lambda: uuid4().hex)
    operator: ComparisonOperator
    indicator: BaseIndicator
    output: str
    threshold: int | float

    @model_validator(mode="after")
    def validate_output(self) -> Self:
        if self.output not in self.indicator.outputs:
            raise ValueError(f"output must be one of {self.indicator.outputs}")
        return self


class LogicalNode(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str = Field(default_factory=lambda: uuid4().hex)
    operator: LogicalOperator
    children: list[ComparisonNode | LogicalNode]

    @model_validator(mode="after")
    def validate_children(self) -> Self:
        if not self.children:
            raise ValueError("logical nodes require at least one child node")
        return self


class DecisionTree(BaseModel):
    root: ComparisonNode | LogicalNode

from __future__ import annotations

from typing import Literal, Self
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator
from services.indicator import BaseIndicator

ComparisonOperator = Literal["<", "<=", ">", ">=", "==", "!="]
LogicalOperator = Literal["AND", "OR"]
DecisionTreeOperator = ComparisonOperator | LogicalOperator

COMPARISON_OPERATORS = {"<", "<=", ">", ">=", "==", "!="}
LOGICAL_OPERATORS = {"AND", "OR"}


class DecisionTreeNode(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str = Field(default_factory=lambda: uuid4().hex)
    operator: DecisionTreeOperator
    indicator: BaseIndicator | None = None
    indicator_col: str | None = None
    threshold: int | float | None = None
    children: list[DecisionTreeNode] | None = None

    @model_validator(mode="after")
    def validate_node(self) -> Self:
        if self.operator in COMPARISON_OPERATORS:
            if not self.indicator:
                raise ValueError("comparison nodes require an indicator")
            if not self.indicator_col:
                raise ValueError("comparison nodes require an indicator_col")
            if self.indicator_col not in self.indicator.outputs:
                raise ValueError(
                    f"indicator_col must be one of {self.indicator.outputs}"
                )
            if self.threshold is None:
                raise ValueError("comparison nodes require a threshold")
            if self.children is not None:
                raise ValueError("comparison nodes cannot define children")
            return self

        if self.operator in LOGICAL_OPERATORS:
            if self.indicator is not None:
                raise ValueError("logical nodes cannot define an indicator")
            if self.indicator_col is not None:
                raise ValueError("logical nodes cannot define an indicator_col")
            if self.threshold is not None:
                raise ValueError("logical nodes cannot define a threshold")
            if not self.children:
                raise ValueError("logical nodes require at least one child node")
            return self

        raise ValueError(f"unsupported operator: {self.operator}")


class DecisionTree(BaseModel):
    root: DecisionTreeNode

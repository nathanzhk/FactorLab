from __future__ import annotations

from typing import Annotated, Literal, Self, Union
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Discriminator, Field, Tag, model_validator
from services.indicator import BaseIndicator

ComparisonOperator = Literal["<", "<=", ">", ">=", "==", "!="]
LogicalOperator = Literal["AND", "OR"]

COMPARISON_OPERATORS = {"<", "<=", ">", ">=", "==", "!="}
LOGICAL_OPERATORS = {"AND", "OR"}


def _node_discriminator(v: dict | BaseModel) -> str:
    operator = v.get("operator") if isinstance(v, dict) else v.operator
    if operator in COMPARISON_OPERATORS:
        return "comparison"
    return "logical"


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
    children: list[DecisionTreeNode]

    @model_validator(mode="after")
    def validate_children(self) -> Self:
        if not self.children:
            raise ValueError("logical nodes require at least one child node")
        return self


DecisionTreeNode = Annotated[
    Union[
        Annotated[ComparisonNode, Tag("comparison")],
        Annotated[LogicalNode, Tag("logical")],
    ],
    Discriminator(_node_discriminator),
]


class DecisionTree(BaseModel):
    root: DecisionTreeNode

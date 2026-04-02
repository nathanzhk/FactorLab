from abc import ABC, abstractmethod
from collections.abc import Mapping

import pandas as pd


class BaseIndicator(ABC):
    outputs: tuple[str, ...] = ()

    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def compute(self, df: pd.DataFrame) -> Mapping[str, pd.Series]:
        pass

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        raw_values = self.compute(result)

        if not isinstance(raw_values, Mapping):
            raise TypeError(
                "compute() must return a mapping of output names to pd.Series"
            )

        values = pd.DataFrame(raw_values, index=result.index)

        missing_outputs = [
            output for output in self.outputs if output not in values.columns
        ]
        if missing_outputs:
            raise ValueError(
                f"compute() missing expected outputs: {', '.join(missing_outputs)}"
            )

        for output in self.outputs:
            result[output] = values[output]

        return result


class IndicatorPipeline:
    def __init__(self, indicators: list[BaseIndicator]):
        seen_outputs: set[tuple[str, ...]] = set()
        self.indicators: list[BaseIndicator] = []
        for indicator in indicators:
            if indicator.outputs not in seen_outputs:
                seen_outputs.add(indicator.outputs)
                self.indicators.append(indicator)

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        all_indicator_columns: list[str] = []

        for indicator in self.indicators:
            result = indicator.apply(result)
            all_indicator_columns.extend(indicator.outputs)

        result["indicators"] = result[all_indicator_columns].apply(
            lambda row: row.to_dict(), axis=1
        )

        return result

from abc import ABC, abstractmethod

import pandas as pd


class BaseIndicator(ABC):
    columns: tuple[str, ...] = ()

    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> pd.Series | pd.DataFrame:
        pass

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        values = self.calculate(result)

        if isinstance(values, pd.Series):
            if len(self.columns) != 1:
                raise ValueError("Series output requires exactly one output column")
            result[self.columns[0]] = values
        elif isinstance(values, pd.DataFrame):
            for col in self.columns:
                result[col] = values[col]
        else:
            raise TypeError("calculate() must return pd.Series or pd.DataFrame")

        return result


class IndicatorPipeline:
    def __init__(self, indicators: list[BaseIndicator]):
        seen: set[int] = set()
        self.indicators: list[BaseIndicator] = []
        for indicator in indicators:
            if id(indicator) not in seen:
                seen.add(id(indicator))
                self.indicators.append(indicator)

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        all_indicator_columns: list[str] = []

        for indicator in self.indicators:
            result = indicator.apply(result)
            all_indicator_columns.extend(indicator.columns)

        result["indicators"] = result[all_indicator_columns].apply(
            lambda row: row.to_dict(), axis=1
        )

        return result

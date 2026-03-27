from abc import ABC, abstractmethod

import pandas as pd


class BaseIndicator(ABC):
    input_columns: tuple[str, ...] = ()
    output_columns: tuple[str, ...] = ()

    def validate(self, df: pd.DataFrame) -> None:
        missing = [col for col in self.input_columns if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> pd.Series | pd.DataFrame:
        pass

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate(df)
        result = df.copy()
        values = self.calculate(result)

        if isinstance(values, pd.Series):
            if len(self.output_columns) != 1:
                raise ValueError("Series output requires exactly one output column")
            result[self.output_columns[0]] = values
        elif isinstance(values, pd.DataFrame):
            for col in self.output_columns:
                result[col] = values[col]
        else:
            raise TypeError("calculate() must return pd.Series or pd.DataFrame")

        return result


class IndicatorPipeline:
    def __init__(self, indicators: list[BaseIndicator]):
        self.indicators = indicators

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        all_indicator_columns: list[str] = []

        for indicator in self.indicators:
            result = indicator.apply(result)
            all_indicator_columns.extend(indicator.output_columns)

        result["indicators"] = result[all_indicator_columns].apply(
            lambda row: row.to_dict(), axis=1
        )

        return result

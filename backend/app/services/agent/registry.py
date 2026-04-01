from services.indicator import BaseIndicator
from services.indicators import (
    AccumulationDistributionIndicatorLine,
    AverageDirectionalIndicator,
    AverageTrueRangeIndicator,
    BollingerBandsIndicator,
    ChaikinMoneyFlowIndicator,
    CommodityChannelIndicator,
    DifferenceOfMovingAveragesIndicator,
    DonchianChannelsBandsIndicator,
    ExponentialMovingAverageIndicator,
    ForceIndicator,
    IchimokuCloudIndicator,
    MoneyFlowIndicator,
    MovingAverageConvergenceDivergenceIndicator,
    OnBalanceVolumeIndicator,
    ParabolicStopAndReverseIndicator,
    RateOfChangeIndicator,
    RelativeStrengthIndicator,
    SimpleMovingAverageIndicator,
    StochasticOscillatorKDJIndicator,
    StochasticRelativeStrengthIndicator,
    TripleExponentialAverageIndicator,
    VolumeWeightedAveragePriceIndicator,
    WilliamsPercentRIndicator,
)

INDICATOR_REGISTRY: dict[str, type[BaseIndicator]] = {
    "RSI": RelativeStrengthIndicator,
    "SMA": SimpleMovingAverageIndicator,
    "EMA": ExponentialMovingAverageIndicator,
    "MACD": MovingAverageConvergenceDivergenceIndicator,
    "BollingerBands": BollingerBandsIndicator,
    "ATR": AverageTrueRangeIndicator,
    "ADX": AverageDirectionalIndicator,
    "CCI": CommodityChannelIndicator,
    "ROC": RateOfChangeIndicator,
    "KDJ": StochasticOscillatorKDJIndicator,
    "StochRSI": StochasticRelativeStrengthIndicator,
    "WilliamsR": WilliamsPercentRIndicator,
    "TRIX": TripleExponentialAverageIndicator,
    "Ichimoku": IchimokuCloudIndicator,
    "DonchianChannels": DonchianChannelsBandsIndicator,
    "ParabolicSAR": ParabolicStopAndReverseIndicator,
    "DMA": DifferenceOfMovingAveragesIndicator,
    "OBV": OnBalanceVolumeIndicator,
    "VWAP": VolumeWeightedAveragePriceIndicator,
    "MFI": MoneyFlowIndicator,
    "CMF": ChaikinMoneyFlowIndicator,
    "ADL": AccumulationDistributionIndicatorLine,
    "Force": ForceIndicator,
}

INDICATOR_CATEGORIES: dict[str, list[str]] = {
    "trend": ["SMA", "EMA", "TRIX", "Ichimoku", "DMA", "ParabolicSAR"],
    "momentum": ["RSI", "MACD", "ROC", "KDJ", "StochRSI", "WilliamsR", "CCI"],
    "volatility": ["BollingerBands", "ATR", "DonchianChannels"],
    "volume": ["OBV", "VWAP", "MFI", "CMF", "ADL", "Force", "ADX"],
}

# Reverse lookup: class name -> registry key
CLASS_NAME_TO_KEY: dict[str, str] = {
    cls.__name__: key for key, cls in INDICATOR_REGISTRY.items()
}


def _get_param_schema(indicator_cls: type[BaseIndicator]) -> dict[str, str]:
    """Extract constructor parameters and their defaults."""
    import inspect

    sig = inspect.signature(indicator_cls.__init__)
    params: dict[str, str] = {}
    for name, param in sig.parameters.items():
        if name == "self":
            continue
        default = param.default if param.default is not inspect.Parameter.empty else "required"
        params[name] = str(default)
    return params


def get_indicator_summary() -> str:
    """Build a concise summary of all indicators for the system prompt."""
    lines: list[str] = []
    for key, cls in INDICATOR_REGISTRY.items():
        params = _get_param_schema(cls)
        param_str = ", ".join(f"{k}={v}" for k, v in params.items()) if params else "no params"
        lines.append(f"- {key} ({cls.__name__}): params({param_str})")
    return "\n".join(lines)


def create_indicator(indicator_type: str, params: dict) -> BaseIndicator:
    """Instantiate an indicator by registry key with given params."""
    if indicator_type not in INDICATOR_REGISTRY:
        raise ValueError(
            f"Unknown indicator '{indicator_type}'. "
            f"Available: {', '.join(INDICATOR_REGISTRY.keys())}"
        )
    cls = INDICATOR_REGISTRY[indicator_type]
    return cls(**params)

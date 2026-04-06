"""Async backtest runner with SSE event streaming.

Re-implements the bar loop from backtest_engine.run_backtest_sync but injects
progress/trade events via an async generator. Core functions (_execute_buy,
_execute_sell, evaluate) are imported unchanged from the engine.
"""

from __future__ import annotations

import json
import math
from collections.abc import AsyncGenerator
from datetime import date
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Interval, SSEEventType
from app.models.backtest import BacktestRequest, BacktestResult, BacktestRunTable, TradeRecord
from app.models.strategy import StrategyConfigDTO, StrategyTable
from services.agent.converter import dict_to_decision_tree
from services.backtest_engine import (
    PortfolioState,
    _execute_buy,
    _execute_sell,
    extract_indicators,
    _QTY_EPSILON,
)
from services.data_providers.binance_provider import BinanceProvider
from services.data_providers.yfinance_provider import YFinanceProvider
from services.decision_tree.evaluator import evaluate
from services.indicator import IndicatorPipeline


def _resolve_interval(interval_str: str) -> Interval:
    """Map a string like '1d' to the Interval enum member."""
    for member in Interval:
        if member.binance_value == interval_str:
            return member
    raise ValueError(f"Unknown interval: {interval_str}")


def _get_provider(data_source: str):
    if data_source == "yfinance":
        return YFinanceProvider()
    return BinanceProvider()


async def _load_strategy_config(
    request: BacktestRequest,
    db: AsyncSession,
) -> StrategyConfigDTO:
    """Build a StrategyConfigDTO from either inline config or a saved strategy."""
    if request.config is not None:
        return request.config

    row = await db.get(StrategyTable, request.strategy_id)
    if row is None:
        raise ValueError(f"Strategy {request.strategy_id} not found")

    out = row.to_strategy_out()
    return StrategyConfigDTO(
        buy_tree=out.parsed_config.get("buy_tree", {}),
        sell_tree=out.parsed_config.get("sell_tree", {}),
        symbol=out.parsed_config.get("symbol", "BTCUSDT"),
        timeframe=out.parsed_config.get("timeframe", "1d"),
        initial_capital=out.parsed_config.get("initial_capital", 10000),
        commission_rate=out.parsed_config.get("commission_rate", 0.001),
        slippage_rate=out.parsed_config.get("slippage_rate", 0.0005),
    )


def _sse_event(event_type: str, content: Any) -> str:
    data = json.dumps({"type": event_type, "content": content})
    return f"data: {data}\n\n"


async def run_backtest_stream(
    request: BacktestRequest,
    db: AsyncSession,
) -> AsyncGenerator[str, None]:
    """Async generator yielding SSE events for a backtest run."""
    strategy_id = request.strategy_id or 0

    try:
        # 1. Resolve config
        config_dto = await _load_strategy_config(request, db)

        # Override symbol/dates from the request-level config popover values
        # The inline config carries these; for strategy_id path, use defaults from saved strategy

        # 2. Convert dict trees to DecisionTree objects
        buy_tree = dict_to_decision_tree(config_dto.buy_tree)
        sell_tree = dict_to_decision_tree(config_dto.sell_tree)

        # 3. Select data provider and fetch OHLCV
        interval = _resolve_interval(request.interval)
        provider = _get_provider(request.data_source)

        yield _sse_event(SSEEventType.PROGRESS, {"percent": 0, "stage": "fetching_data"})

        df = provider.fetch_ohlcv(
            symbol=config_dto.symbol,
            interval=interval,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        if df.empty:
            yield _sse_event(SSEEventType.ERROR, "No data returned for the given parameters")
            yield "data: [DONE]\n\n"
            return

        # 4. Yield candles event
        candles = []
        for _, row in df.iterrows():
            candles.append({
                "time": str(row["datetime"]),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]),
            })
        yield _sse_event(SSEEventType.CANDLES, candles)

        # 5. Apply indicators
        buy_indicators = extract_indicators(buy_tree)
        sell_indicators = extract_indicators(sell_tree)
        df = IndicatorPipeline(buy_indicators + sell_indicators).apply(df)

        # Build a StrategyConfig with live DecisionTree objects for the engine functions
        from app.models.strategy import StrategyConfig
        engine_config = StrategyConfig(
            symbol=config_dto.symbol,
            timeframe=config_dto.timeframe,
            initial_capital=config_dto.initial_capital,
            buy_tree=buy_tree,
            buy_size_pct=config_dto.buy_size_pct,
            sell_tree=sell_tree,
            sell_size_pct=config_dto.sell_size_pct,
            stop_loss_pct=config_dto.stop_loss_pct,
            take_profit_pct=config_dto.take_profit_pct,
            commission_rate=config_dto.commission_rate,
            slippage_rate=config_dto.slippage_rate,
        )

        # 6. Run bar loop with progress streaming
        state = PortfolioState(cash=engine_config.initial_capital)
        total_bars = len(df)
        progress_step = max(1, total_bars // 20)  # ~5% increments
        all_trades: list[TradeRecord] = []
        equity_curve: list[dict] = []

        yield _sse_event(SSEEventType.PROGRESS, {"percent": 5, "stage": "running_backtest"})

        for i in range(total_bars):
            row = df.iloc[i]
            close_price = row["close"]
            row_time = row["datetime"]

            buy_res, _ = evaluate(buy_tree.root, row)
            sell_res, _ = evaluate(sell_tree.root, row)

            trades: list[TradeRecord] = []

            # Priority 1: stop-loss / take-profit
            if state.position_qty > 0 and state.avg_entry_price > 0:
                unrealized_pct = (close_price - state.avg_entry_price) / state.avg_entry_price
                if engine_config.stop_loss_pct > 0 and unrealized_pct <= -engine_config.stop_loss_pct:
                    trade = _execute_sell(state, close_price, state.position_qty, "stop_loss", engine_config)
                    if trade is not None:
                        trade.exit_time = row_time
                        trades.append(trade)
                elif engine_config.take_profit_pct > 0 and unrealized_pct >= engine_config.take_profit_pct:
                    trade = _execute_sell(state, close_price, state.position_qty, "take_profit", engine_config)
                    if trade is not None:
                        trade.exit_time = row_time
                        trades.append(trade)

            # Priority 2: sell signal
            if not trades and sell_res and state.position_qty > 0:
                sell_qty = state.position_qty * engine_config.sell_size_pct
                trade = _execute_sell(state, close_price, sell_qty, "signal", engine_config)
                if trade is not None:
                    trade.exit_time = row_time
                    trades.append(trade)

            # Priority 3: buy signal
            if not trades and buy_res:
                _execute_buy(state, close_price, row_time, engine_config)

            # Stream trade events live
            for trade in trades:
                all_trades.append(trade)
                yield _sse_event(SSEEventType.TRADE, trade.model_dump(mode="json"))

            equity = state.cash + state.position_qty * close_price
            equity_curve.append({"time": str(row_time), "value": round(equity, 2)})

            # Stream progress events
            if (i + 1) % progress_step == 0 or i == total_bars - 1:
                pct = min(95, int(5 + (i + 1) / total_bars * 90))
                yield _sse_event(SSEEventType.PROGRESS, {"percent": pct, "stage": "running_backtest"})

        # Force-close remaining position
        if state.position_qty > _QTY_EPSILON and len(df) > 0:
            last_row = df.iloc[-1]
            trade = _execute_sell(state, last_row["close"], state.position_qty, "signal", engine_config)
            if trade is not None:
                trade.exit_time = last_row["datetime"]
                all_trades.append(trade)
                equity_curve[-1]["value"] = round(state.cash, 2)
                yield _sse_event(SSEEventType.TRADE, trade.model_dump(mode="json"))

        # 7. Compute summary metrics
        result = _compute_metrics(all_trades, equity_curve, engine_config.initial_capital, total_bars)

        yield _sse_event(SSEEventType.PROGRESS, {"percent": 100, "stage": "complete"})
        yield _sse_event(SSEEventType.RESULT, result.model_dump(mode="json"))

        # 8. Persist to DB
        run_row = BacktestRunTable(
            strategy_id=strategy_id,
            status="completed",
            result_json=json.dumps(result.model_dump(mode="json")),
            config_json=json.dumps(request.model_dump(mode="json")),
        )
        db.add(run_row)
        await db.commit()

    except Exception as e:
        yield _sse_event(SSEEventType.ERROR, str(e))
        if strategy_id:
            run_row = BacktestRunTable(
                strategy_id=strategy_id,
                status="failed",
                error_message=str(e),
                config_json=json.dumps(request.model_dump(mode="json")),
            )
            db.add(run_row)
            await db.commit()

    yield "data: [DONE]\n\n"


def _compute_metrics(
    trades: list[TradeRecord],
    equity_curve: list[dict],
    initial_capital: float,
    total_bars: int,
) -> BacktestResult:
    """Compute backtest summary metrics from trades and equity curve."""
    if not equity_curve:
        return BacktestResult(
            total_return=0, annualized_return=0, max_drawdown=0,
            sharpe_ratio=0, win_rate=0, profit_factor=0,
            total_trades=0, trades=[], equity_curve=[],
        )

    final_equity = equity_curve[-1]["value"]
    total_return = (final_equity - initial_capital) / initial_capital

    # Annualized return (assume 252 trading days)
    n_days = max(1, total_bars)
    annualized_return = (1 + total_return) ** (252 / n_days) - 1 if total_return > -1 else -1.0

    # Max drawdown
    peak = initial_capital
    max_dd = 0.0
    for point in equity_curve:
        val = point["value"]
        if val > peak:
            peak = val
        dd = (peak - val) / peak if peak > 0 else 0
        if dd > max_dd:
            max_dd = dd

    # Sharpe ratio (daily returns)
    values = [p["value"] for p in equity_curve]
    if len(values) > 1:
        returns = [(values[i] - values[i - 1]) / values[i - 1] if values[i - 1] > 0 else 0 for i in range(1, len(values))]
        mean_ret = np.mean(returns)
        std_ret = np.std(returns)
        sharpe = (mean_ret / std_ret * math.sqrt(252)) if std_ret > 0 else 0.0
    else:
        sharpe = 0.0

    # Win rate, profit factor
    total_trades = len(trades)
    wins = [t for t in trades if t.pnl > 0]
    losses = [t for t in trades if t.pnl <= 0]
    win_rate = len(wins) / total_trades if total_trades > 0 else 0
    gross_profit = sum(t.pnl for t in wins)
    gross_loss = abs(sum(t.pnl for t in losses))
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else float("inf") if gross_profit > 0 else 0

    return BacktestResult(
        total_return=round(total_return, 6),
        annualized_return=round(annualized_return, 6),
        max_drawdown=round(max_dd, 6),
        sharpe_ratio=round(float(sharpe), 4),
        win_rate=round(win_rate, 4),
        profit_factor=round(profit_factor, 4) if profit_factor != float("inf") else 999.99,
        total_trades=total_trades,
        trades=trades,
        equity_curve=equity_curve,
    )

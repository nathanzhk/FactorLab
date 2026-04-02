from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd
from services.decision_tree.evaluator import evaluate
from services.decision_tree.tree import ComparisonNode, DecisionTree, LogicalNode
from services.indicator import BaseIndicator, IndicatorPipeline

from app.core.constants import OrderSide
from app.models.backtest import TradeRecord
from app.models.strategy import StrategyConfig


@dataclass
class PortfolioState:
    cash: float
    position_qty: float = 0.0
    avg_entry_price: float = 0.0


def extract_indicators(tree: DecisionTree) -> list[BaseIndicator]:
    result: list[BaseIndicator] = []

    def traverse(node: ComparisonNode | LogicalNode) -> None:
        if isinstance(node, ComparisonNode):
            result.append(node.indicator)
        else:
            for child in node.children:
                traverse(child)

    traverse(tree.root)
    return result


def _execute_buy(
    state: PortfolioState,
    price: float,
    config: StrategyConfig,
) -> TradeRecord | None:
    portfolio_value = state.cash + state.position_qty * price
    buy_budget = portfolio_value * config.buy_size_pct
    exec_price = price * (1 + config.slippage_rate)
    affordable = state.cash / (exec_price * (1 + config.commission_rate))
    desired_qty = buy_budget / (exec_price * (1 + config.commission_rate))
    qty = min(desired_qty, affordable)

    if qty <= 0:
        return None

    cost = qty * exec_price
    commission = cost * config.commission_rate

    if cost + commission > state.cash:
        return None

    total_qty = state.position_qty + qty
    state.avg_entry_price = (
        (state.position_qty * state.avg_entry_price + qty * exec_price) / total_qty
    )
    state.position_qty = total_qty
    state.cash -= cost + commission

    return TradeRecord(
        entry_price=exec_price,
        exit_price=exec_price,
        entry_time=pd.Timestamp(0),  # placeholder, set by caller
        exit_time=pd.Timestamp(0),
        quantity=qty,
        pnl=-commission,
        pnl_pct=0.0,
        side=OrderSide.BUY,
        exit_reason="signal",
    )


def _execute_sell(
    state: PortfolioState,
    price: float,
    sell_qty: float,
    exit_reason: Literal["signal", "stop_loss", "take_profit"],
    config: StrategyConfig,
) -> TradeRecord | None:
    if sell_qty <= 0 or state.position_qty <= 0:
        return None

    sell_qty = min(sell_qty, state.position_qty)
    exec_price = price * (1 - config.slippage_rate)
    proceeds = sell_qty * exec_price
    commission = proceeds * config.commission_rate

    entry_price = state.avg_entry_price
    pnl = (exec_price - entry_price) * sell_qty - commission
    pnl_pct = (exec_price - entry_price) / entry_price if entry_price else 0.0

    state.position_qty -= sell_qty
    state.cash += proceeds - commission

    if state.position_qty == 0:
        state.avg_entry_price = 0.0

    return TradeRecord(
        entry_price=entry_price,
        exit_price=exec_price,
        entry_time=pd.Timestamp(0),  # placeholder, set by caller
        exit_time=pd.Timestamp(0),
        quantity=sell_qty,
        pnl=pnl,
        pnl_pct=pnl_pct,
        side=OrderSide.SELL,
        exit_reason=exit_reason,
    )


def run_backtest_sync(
    config: StrategyConfig,
    df: pd.DataFrame,
) -> pd.DataFrame:
    # Phase 1: compute all indicators
    buy_indicators = extract_indicators(config.buy_tree)
    sell_indicators = extract_indicators(config.sell_tree)
    df = IndicatorPipeline(buy_indicators + sell_indicators).apply(df)

    state = PortfolioState(cash=config.initial_capital)

    buy_decision_res_col: list[bool] = []
    buy_decision_log_col: list[dict | None] = []
    sell_decision_res_col: list[bool] = []
    sell_decision_log_col: list[dict | None] = []
    trade_record_col: list[dict | None] = []
    current_equity_col: list[float] = []

    for i in range(len(df)):
        row = df.iloc[i]
        close_price = row["close"]
        row_time = row["datetime"]

        # Evaluate both trees
        buy_res, buy_log = evaluate(config.buy_tree.root, row)
        sell_res, sell_log = evaluate(config.sell_tree.root, row)

        buy_decision_res_col.append(buy_res)
        buy_decision_log_col.append(buy_log.model_dump())
        sell_decision_res_col.append(sell_res)
        sell_decision_log_col.append(sell_log.model_dump())

        trade: TradeRecord | None = None

        # Priority 1: stop-loss / take-profit
        if state.position_qty > 0 and state.avg_entry_price > 0:
            unrealized_pct = (close_price - state.avg_entry_price) / state.avg_entry_price
            if unrealized_pct <= -config.stop_loss_pct:
                trade = _execute_sell(
                    state, close_price, state.position_qty, "stop_loss", config
                )
            elif unrealized_pct >= config.take_profit_pct:
                trade = _execute_sell(
                    state, close_price, state.position_qty, "take_profit", config
                )

        # Priority 2: sell signal
        if trade is None and sell_res and state.position_qty > 0:
            sell_qty = state.position_qty * config.sell_size_pct
            trade = _execute_sell(state, close_price, sell_qty, "signal", config)

        # Priority 3: buy signal
        if trade is None and buy_res:
            trade = _execute_buy(state, close_price, config)

        if trade is not None:
            trade.entry_time = row_time
            trade.exit_time = row_time
            trade_record_col.append(trade.model_dump())
        else:
            trade_record_col.append(None)

        equity = state.cash + state.position_qty * close_price
        current_equity_col.append(equity)

    # Force-close remaining position at last row
    if state.position_qty > 0 and len(df) > 0:
        last_row = df.iloc[-1]
        trade = _execute_sell(
            state, last_row["close"], state.position_qty, "signal", config
        )
        if trade is not None:
            trade.entry_time = last_row["datetime"]
            trade.exit_time = last_row["datetime"]
            trade_record_col[-1] = trade.model_dump()
            current_equity_col[-1] = state.cash

    return df.assign(
        buy_decision_res=buy_decision_res_col,
        buy_decision_log=pd.Series(buy_decision_log_col, index=df.index),
        sell_decision_res=sell_decision_res_col,
        sell_decision_log=pd.Series(sell_decision_log_col, index=df.index),
        trade_record=pd.Series(trade_record_col, index=df.index),
        current_equity=current_equity_col,
    )

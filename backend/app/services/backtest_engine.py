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

_QTY_EPSILON = 1e-9


@dataclass
class PortfolioState:
    cash: float
    position_qty: float = 0.0
    avg_entry_price: float = 0.0
    entry_time: pd.Timestamp | None = None
    buy_commission_accum: float = 0.0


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
    row_time: pd.Timestamp,
    config: StrategyConfig,
) -> bool:
    portfolio_value = state.cash + state.position_qty * price
    buy_budget = portfolio_value * config.buy_size_pct
    exec_price = price * (1 + config.slippage_rate)
    affordable = state.cash / (exec_price * (1 + config.commission_rate))
    desired_qty = buy_budget / (exec_price * (1 + config.commission_rate))
    qty = min(desired_qty, affordable)

    if qty <= 0:
        return False

    cost = qty * exec_price
    commission = cost * config.commission_rate

    if cost + commission > state.cash:
        return False

    opening_new = state.position_qty < _QTY_EPSILON
    total_qty = state.position_qty + qty
    state.avg_entry_price = (
        (state.position_qty * state.avg_entry_price + qty * exec_price) / total_qty
    )
    state.position_qty = total_qty
    state.cash -= cost + commission
    state.buy_commission_accum += commission

    if opening_new:
        state.entry_time = row_time

    return True


def _execute_sell(
    state: PortfolioState,
    price: float,
    sell_qty: float,
    exit_reason: Literal["signal", "stop_loss", "take_profit"],
    config: StrategyConfig,
) -> TradeRecord | None:
    if sell_qty <= 0 or state.position_qty < _QTY_EPSILON:
        return None

    sell_qty = min(sell_qty, state.position_qty)
    exec_price = price * (1 - config.slippage_rate)
    proceeds = sell_qty * exec_price
    sell_commission = proceeds * config.commission_rate

    buy_commission_share = state.buy_commission_accum * (sell_qty / state.position_qty)

    entry_price = state.avg_entry_price
    pnl = (exec_price - entry_price) * sell_qty - sell_commission - buy_commission_share
    pnl_pct = (exec_price - entry_price) / entry_price if entry_price else 0.0

    entry_time = state.entry_time or pd.Timestamp(0)

    state.buy_commission_accum -= buy_commission_share
    state.position_qty -= sell_qty
    state.cash += proceeds - sell_commission

    if state.position_qty < _QTY_EPSILON:
        state.position_qty = 0.0
        state.avg_entry_price = 0.0
        state.entry_time = None
        state.buy_commission_accum = 0.0

    return TradeRecord(
        entry_price=entry_price,
        exit_price=exec_price,
        entry_time=entry_time,
        exit_time=pd.Timestamp(0),  # placeholder, set by caller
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
    buy_indicators = extract_indicators(config.buy_tree)
    sell_indicators = extract_indicators(config.sell_tree)
    df = IndicatorPipeline(buy_indicators + sell_indicators).apply(df)

    state = PortfolioState(cash=config.initial_capital)

    buy_decision_res_col: list[bool] = []
    buy_decision_log_col: list[dict | None] = []
    sell_decision_res_col: list[bool] = []
    sell_decision_log_col: list[dict | None] = []
    trade_record_col: list[list[dict]] = []
    current_equity_col: list[float] = []

    for i in range(len(df)):
        row = df.iloc[i]
        close_price = row["close"]
        row_time = row["datetime"]

        buy_res, buy_log = evaluate(config.buy_tree.root, row)
        sell_res, sell_log = evaluate(config.sell_tree.root, row)

        buy_decision_res_col.append(buy_res)
        buy_decision_log_col.append(buy_log.model_dump())
        sell_decision_res_col.append(sell_res)
        sell_decision_log_col.append(sell_log.model_dump())

        trades: list[TradeRecord] = []

        # Priority 1: stop-loss / take-profit
        if state.position_qty > 0 and state.avg_entry_price > 0:
            unrealized_pct = (close_price - state.avg_entry_price) / state.avg_entry_price
            if unrealized_pct <= -config.stop_loss_pct:
                trade = _execute_sell(
                    state, close_price, state.position_qty, "stop_loss", config
                )
                if trade is not None:
                    trade.exit_time = row_time
                    trades.append(trade)
            elif unrealized_pct >= config.take_profit_pct:
                trade = _execute_sell(
                    state, close_price, state.position_qty, "take_profit", config
                )
                if trade is not None:
                    trade.exit_time = row_time
                    trades.append(trade)

        # Priority 2: sell signal
        if not trades and sell_res and state.position_qty > 0:
            sell_qty = state.position_qty * config.sell_size_pct
            trade = _execute_sell(state, close_price, sell_qty, "signal", config)
            if trade is not None:
                trade.exit_time = row_time
                trades.append(trade)

        # Priority 3: buy signal
        if not trades and buy_res:
            _execute_buy(state, close_price, row_time, config)

        trade_record_col.append([t.model_dump() for t in trades])

        equity = state.cash + state.position_qty * close_price
        current_equity_col.append(equity)

    # Force-close remaining position at last row
    if state.position_qty > _QTY_EPSILON and len(df) > 0:
        last_row = df.iloc[-1]
        trade = _execute_sell(
            state, last_row["close"], state.position_qty, "signal", config
        )
        if trade is not None:
            trade.exit_time = last_row["datetime"]
            trade_record_col[-1].append(trade.model_dump())
            current_equity_col[-1] = state.cash

    return df.assign(
        buy_decision_res=buy_decision_res_col,
        buy_decision_log=pd.Series(buy_decision_log_col, index=df.index),
        sell_decision_res=sell_decision_res_col,
        sell_decision_log=pd.Series(sell_decision_log_col, index=df.index),
        trade_record=pd.Series(trade_record_col, index=df.index),
        current_equity=current_equity_col,
    )

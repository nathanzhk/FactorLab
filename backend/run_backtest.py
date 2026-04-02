"""
BTCUSDT Daily Backtest: SMA Crossover + RSI Strategy
Buy:  SMA(20) > SMA(50) AND RSI(14) < 70
Sell: SMA(20) < SMA(50) OR RSI(14) > 80
Stop-loss: 8%, Take-profit: 20%
"""

import sys
from datetime import date
from pathlib import Path

# Ensure app/ is on the import path
sys.path.insert(0, str(Path(__file__).resolve().parent / "app"))

import pandas as pd
from core.constants import Interval
from services.backtest_engine import run_backtest_sync
from services.data_providers.binance_provider import BinanceProvider
from services.decision_tree.tree import ComparisonNode, DecisionTree, LogicalNode
from services.indicators.simple_moving_average import SimpleMovingAverageIndicator
from services.indicators.relative_strength import RelativeStrengthIndicator

from app.models.strategy import StrategyConfig

# ── Indicators ──────────────────────────────────────────────
sma_20 = SimpleMovingAverageIndicator(period=20)
sma_50 = SimpleMovingAverageIndicator(period=50)
rsi_14 = RelativeStrengthIndicator(period=14)

# ── Buy tree: SMA(20) > SMA(50) AND RSI < 70 ──────────────
buy_tree = DecisionTree(
    root=LogicalNode(
        operator="AND",
        children=[
            ComparisonNode(operator=">", indicator=sma_20, output="sma_20", threshold=0),
            ComparisonNode(operator="<", indicator=sma_50, output="sma_50", threshold=0),
            ComparisonNode(operator="<", indicator=rsi_14, output="rsi_14", threshold=70),
        ],
    )
)

# Wait — the decision tree compares indicator output to a fixed threshold,
# not to another indicator. For SMA crossover we need a different approach.
# We can use the DOMA (Difference of Moving Averages) indicator instead.

from services.indicators.difference_of_moving_averages import (
    DifferenceOfMovingAveragesIndicator,
)

doma = DifferenceOfMovingAveragesIndicator(short_period=20, long_period=50)

# Buy: DOMA(20,50) > 0 AND RSI(14) < 70
buy_tree = DecisionTree(
    root=LogicalNode(
        operator="AND",
        children=[
            ComparisonNode(
                operator=">",
                indicator=doma,
                output=doma.outputs[0],
                threshold=0,
            ),
            ComparisonNode(
                operator="<",
                indicator=rsi_14,
                output="rsi_14",
                threshold=70,
            ),
        ],
    )
)

# Sell: DOMA(20,50) < 0 OR RSI(14) > 80
sell_tree = DecisionTree(
    root=LogicalNode(
        operator="OR",
        children=[
            ComparisonNode(
                operator="<",
                indicator=doma,
                output=doma.outputs[0],
                threshold=0,
            ),
            ComparisonNode(
                operator=">",
                indicator=rsi_14,
                output="rsi_14",
                threshold=80,
            ),
        ],
    )
)

config = StrategyConfig(
    symbol="BTCUSDT",
    timeframe="1d",
    initial_capital=100_000.0,
    buy_tree=buy_tree,
    buy_size_pct=0.5,
    sell_tree=sell_tree,
    sell_size_pct=1.0,
    stop_loss_pct=0.08,
    take_profit_pct=0.20,
)

# ── Fetch data ──────────────────────────────────────────────
print("Fetching BTCUSDT daily data from Binance...")
provider = BinanceProvider()
df = provider.fetch_ohlcv(
    symbol="BTCUSDT",
    interval=Interval.DAY_1,
    start_date=date(2025, 1, 1),
    end_date=date(2026, 12, 31),
)
print(f"Loaded {len(df)} candles: {df['datetime'].iloc[0].date()} → {df['datetime'].iloc[-1].date()}\n")

# ── Run backtest ────────────────────────────────────────────
result_df = run_backtest_sync(config, df)

# ── Extract trades ──────────────────────────────────────────
trades: list[dict] = []
for row_trades in result_df["trade_record"]:
    trades.extend(row_trades)

# ── Print trade records ─────────────────────────────────────
print("=" * 110)
print(f"{'#':>3}  {'Entry Date':<12} {'Exit Date':<12} {'Entry $':>12} {'Exit $':>12} "
      f"{'Qty':>10} {'PnL $':>12} {'PnL %':>8} {'Reason':<10}")
print("-" * 110)

total_pnl = 0.0
wins, losses = 0, 0
for i, t in enumerate(trades, 1):
    entry_dt = pd.Timestamp(t["entry_time"]).strftime("%Y-%m-%d")
    exit_dt = pd.Timestamp(t["exit_time"]).strftime("%Y-%m-%d")
    pnl = t["pnl"]
    total_pnl += pnl
    if pnl >= 0:
        wins += 1
    else:
        losses += 1
    print(
        f"{i:>3}  {entry_dt:<12} {exit_dt:<12} {t['entry_price']:>12,.2f} {t['exit_price']:>12,.2f} "
        f"{t['quantity']:>10.6f} {pnl:>12,.2f} {t['pnl_pct']:>7.2%} {t['exit_reason']:<10}"
    )

print("-" * 110)
total_trades = len(trades)
win_rate = wins / total_trades * 100 if total_trades else 0
final_equity = result_df["current_equity"].iloc[-1]
total_return = (final_equity - config.initial_capital) / config.initial_capital

print(f"\nTotal trades: {total_trades}  |  Wins: {wins}  |  Losses: {losses}  |  Win rate: {win_rate:.1f}%")
print(f"Total PnL: ${total_pnl:,.2f}")
print(f"Final equity: ${final_equity:,.2f}  |  Total return: {total_return:.2%}")

# ── Max drawdown ────────────────────────────────────────────
equity = result_df["current_equity"]
peak = equity.cummax()
drawdown = (equity - peak) / peak
max_dd = drawdown.min()
print(f"Max drawdown: {max_dd:.2%}")

# ── Portfolio equity line (ASCII) ───────────────────────────
print("\n" + "=" * 80)
print("PORTFOLIO EQUITY CURVE")
print("=" * 80)

eq_values = equity.tolist()
dates = result_df["datetime"].tolist()
n = len(eq_values)

# Sample ~60 points for the chart
step = max(1, n // 60)
sampled_eq = [eq_values[i] for i in range(0, n, step)]
sampled_dates = [dates[i] for i in range(0, n, step)]

min_eq = min(sampled_eq)
max_eq = max(sampled_eq)
chart_width = 60

for d, v in zip(sampled_dates, sampled_eq):
    if max_eq == min_eq:
        bar_len = chart_width
    else:
        bar_len = int((v - min_eq) / (max_eq - min_eq) * chart_width)
    label = pd.Timestamp(d).strftime("%Y-%m-%d")
    print(f"{label} |{'█' * bar_len}{' ' * (chart_width - bar_len)}| ${v:>12,.0f}")

print(f"\n{'Min':>10}: ${min_eq:>12,.0f}    {'Max':>10}: ${max_eq:>12,.0f}")

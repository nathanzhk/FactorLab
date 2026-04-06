import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { X } from 'lucide-react'
import { useStrategyStore } from '@/stores/strategyStore'
import { useBacktestStore } from '@/stores/backtestStore'
import type { BacktestRequest } from '@/types'

interface Props {
  onClose: () => void
}

export function BacktestConfigPopover({ onClose }: Props) {
  const { t } = useTranslation()
  const buyTree = useStrategyStore((s) => s.buyTree)
  const sellTree = useStrategyStore((s) => s.sellTree)
  const selectedStrategyId = useStrategyStore((s) => s.selectedStrategyId)
  const runBacktest = useBacktestStore((s) => s.runBacktest)

  const [symbol, setSymbol] = useState('BTCUSDT')
  const [startDate, setStartDate] = useState('2024-01-01')
  const [endDate, setEndDate] = useState('2025-01-01')
  const [capital, setCapital] = useState('10000')
  const [dataSource, setDataSource] = useState<'binance' | 'yfinance'>('binance')
  const [interval, setInterval] = useState('1d')
  const [stopLoss, setStopLoss] = useState('0')
  const [takeProfit, setTakeProfit] = useState('0')

  const handleRun = () => {
    const request: BacktestRequest = {
      start_date: startDate,
      end_date: endDate,
      data_source: dataSource,
      interval,
    }

    if (selectedStrategyId) {
      request.strategy_id = selectedStrategyId
    } else if (buyTree && sellTree) {
      request.config = {
        symbol,
        timeframe: interval,
        initial_capital: Number(capital),
        buy_tree: buyTree,
        buy_size_pct: 1.0,
        sell_tree: sellTree,
        sell_size_pct: 1.0,
        stop_loss_pct: Number(stopLoss) / 100,
        take_profit_pct: Number(takeProfit) / 100,
        commission_rate: 0.001,
        slippage_rate: 0.0005,
      }
    }

    runBacktest(request)
    onClose()
  }

  const inputClass = 'mt-0.5 w-full rounded border border-input bg-background px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring'

  return (
    <div className="absolute bottom-full right-0 z-10 mb-2 w-64 rounded-lg border border-border bg-card p-3 shadow-lg">
      <div className="mb-2 flex items-center justify-between">
        <span className="text-xs font-medium">{t('chat.runBacktest')}</span>
        <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
          <X className="h-3.5 w-3.5" />
        </button>
      </div>
      <div className="space-y-2">
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.symbol')}</span>
          <input value={symbol} onChange={(e) => setSymbol(e.target.value)} className={inputClass} />
        </label>
        <div className="flex gap-2">
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">{t('backtest.startDate')}</span>
            <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className={inputClass} />
          </label>
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">{t('backtest.endDate')}</span>
            <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className={inputClass} />
          </label>
        </div>
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.initialCapital')}</span>
          <input type="number" value={capital} onChange={(e) => setCapital(e.target.value)} className={inputClass} />
        </label>
        <div className="flex gap-2">
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">Data Source</span>
            <select value={dataSource} onChange={(e) => setDataSource(e.target.value as 'binance' | 'yfinance')} className={inputClass}>
              <option value="binance">Binance</option>
              <option value="yfinance">yfinance</option>
            </select>
          </label>
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">Interval</span>
            <select value={interval} onChange={(e) => setInterval(e.target.value)} className={inputClass}>
              <option value="1d">1 Day</option>
              <option value="1h">1 Hour</option>
              <option value="15m">15 Min</option>
              <option value="5m">5 Min</option>
              <option value="1w">1 Week</option>
            </select>
          </label>
        </div>
        <div className="flex gap-2">
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">Stop Loss %</span>
            <input type="number" min="0" max="100" value={stopLoss} onChange={(e) => setStopLoss(e.target.value)} className={inputClass} />
          </label>
          <label className="block flex-1">
            <span className="text-xs text-muted-foreground">Take Profit %</span>
            <input type="number" min="0" max="100" value={takeProfit} onChange={(e) => setTakeProfit(e.target.value)} className={inputClass} />
          </label>
        </div>
        <div className="flex gap-2 pt-1">
          <button
            onClick={onClose}
            className="flex-1 rounded border border-border px-2 py-1 text-xs hover:bg-accent"
          >
            {t('backtest.cancel')}
          </button>
          <button
            onClick={handleRun}
            className="flex-1 rounded bg-primary px-2 py-1 text-xs text-primary-foreground hover:bg-primary/90"
          >
            {t('backtest.run')}
          </button>
        </div>
      </div>
    </div>
  )
}

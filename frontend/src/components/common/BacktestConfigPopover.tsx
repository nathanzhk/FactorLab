import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { X } from 'lucide-react'

interface Props {
  onClose: () => void
}

export function BacktestConfigPopover({ onClose }: Props) {
  const { t } = useTranslation()
  const [symbol, setSymbol] = useState('BTCUSDT')
  const [startDate, setStartDate] = useState('2024-01-01')
  const [endDate, setEndDate] = useState('2025-01-01')
  const [capital, setCapital] = useState('10000')

  const handleRun = () => {
    // TODO: wire to backtest API when endpoint supports config-based runs
    console.log('Run backtest:', { symbol, startDate, endDate, capital: Number(capital) })
    onClose()
  }

  return (
    <div className="absolute bottom-full right-0 z-10 mb-2 w-56 rounded-lg border border-border bg-card p-3 shadow-lg">
      <div className="mb-2 flex items-center justify-between">
        <span className="text-xs font-medium">{t('chat.runBacktest')}</span>
        <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
          <X className="h-3.5 w-3.5" />
        </button>
      </div>
      <div className="space-y-2">
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.symbol')}</span>
          <input
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            className="mt-0.5 w-full rounded border border-input bg-background px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
          />
        </label>
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.startDate')}</span>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="mt-0.5 w-full rounded border border-input bg-background px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
          />
        </label>
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.endDate')}</span>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="mt-0.5 w-full rounded border border-input bg-background px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
          />
        </label>
        <label className="block">
          <span className="text-xs text-muted-foreground">{t('backtest.initialCapital')}</span>
          <input
            type="number"
            value={capital}
            onChange={(e) => setCapital(e.target.value)}
            className="mt-0.5 w-full rounded border border-input bg-background px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
          />
        </label>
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

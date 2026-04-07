import { useTranslation } from 'react-i18next'
import { useBacktestStore } from '@/stores/backtestStore'
import { formatPercent, formatNumber, formatCurrency } from '@/lib/utils'

export function BacktestMetrics() {
  const { t } = useTranslation()
  const result = useBacktestStore((s) => s.result)
  const status = useBacktestStore((s) => s.status)
  const progress = useBacktestStore((s) => s.progress)

  if (status === 'running') {
    return (
      <div className="space-y-2">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          {t('status.metrics')}
        </h3>
        <p className="text-xs text-muted-foreground">{t('backtest.running')}</p>
        <div className="h-1.5 overflow-hidden rounded-full bg-secondary">
          <div
            className="h-full rounded-full bg-primary transition-all duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="text-right font-mono text-xs text-muted-foreground">
          {progress.toFixed(0)}%
        </p>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="space-y-2">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          {t('status.metrics')}
        </h3>
        <p className="text-xs text-muted-foreground">{t('status.noBacktest')}</p>
      </div>
    )
  }

  const metrics = [
    { label: t('status.totalReturn'), value: formatPercent(result.total_return), color: result.total_return >= 0 ? 'text-success' : 'text-danger' },
    { label: t('status.annualizedReturn'), value: formatPercent(result.annualized_return), color: result.annualized_return >= 0 ? 'text-success' : 'text-danger' },
    { label: t('status.maxDrawdown'), value: formatPercent(result.max_drawdown), color: 'text-danger' },
    { label: t('status.sharpeRatio'), value: formatNumber(result.sharpe_ratio), color: '' },
    { label: t('status.winRate'), value: formatPercent(result.win_rate), color: '' },
    { label: t('status.profitFactor'), value: formatNumber(result.profit_factor), color: '' },
    { label: t('status.totalTrades'), value: String(result.total_trades), color: '' },
    { label: t('status.totalValue'), value: result.equity_curve?.length ? formatCurrency(result.equity_curve[result.equity_curve.length - 1].value) : '--', color: '' },
  ]

  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        {t('status.metrics')}
      </h3>
      <div className="space-y-1.5">
        {metrics.map((m) => (
          <div key={m.label} className="flex items-center justify-between text-xs">
            <span className="text-muted-foreground">{m.label}</span>
            <span className={`font-mono font-medium ${m.color}`}>{m.value}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

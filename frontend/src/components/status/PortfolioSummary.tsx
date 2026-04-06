import { useTranslation } from 'react-i18next'
import { useBacktestStore } from '@/stores/backtestStore'
import { formatCurrency } from '@/lib/utils'

export function PortfolioSummary() {
  const { t } = useTranslation()
  const result = useBacktestStore((s) => s.result)
  const status = useBacktestStore((s) => s.status)

  const items = [
    {
      label: t('status.totalReturn'),
      value: result ? `${(result.total_return * 100).toFixed(2)}%` : '--',
      color: result && result.total_return >= 0 ? 'text-success' : 'text-danger',
    },
    {
      label: t('status.totalTrades'),
      value: result?.total_trades ?? '--',
    },
    {
      label: t('status.totalValue'),
      value: result?.equity_curve?.length
        ? formatCurrency(result.equity_curve[result.equity_curve.length - 1].value)
        : '--',
    },
  ]

  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        {t('status.portfolio')}
      </h3>
      {status === 'idle' ? (
        <p className="text-xs text-muted-foreground">{t('status.noBacktest')}</p>
      ) : (
        <div className="space-y-1.5">
          {items.map((item) => (
            <div key={item.label} className="flex items-center justify-between text-xs">
              <span className="text-muted-foreground">{item.label}</span>
              <span className={`font-mono font-medium ${item.color ?? ''}`}>
                {item.value}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

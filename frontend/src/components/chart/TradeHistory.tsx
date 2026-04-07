import { useTranslation } from 'react-i18next'
import { useBacktestStore } from '@/stores/backtestStore'
import { formatCurrency, formatPercent } from '@/lib/utils'

export function TradeHistory() {
  const { t } = useTranslation()
  const trades = useBacktestStore((s) => s.trades)

  if (trades.length === 0) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
        {t('chart.tradesEmpty')}
      </div>
    )
  }

  return (
    <div className="h-full overflow-auto">
      <table className="w-full text-xs">
        <thead className="sticky top-0 bg-background">
          <tr className="border-b border-border text-left text-muted-foreground">
            <th className="px-3 py-2 font-medium">#</th>
            <th className="px-3 py-2 font-medium">{t('chart.tradeEntry')}</th>
            <th className="px-3 py-2 font-medium">{t('chart.tradeExit')}</th>
            <th className="px-3 py-2 font-medium text-right">{t('chart.tradeQty')}</th>
            <th className="px-3 py-2 font-medium text-right">{t('chart.tradePnl')}</th>
            <th className="px-3 py-2 font-medium">{t('chart.tradeReason')}</th>
          </tr>
        </thead>
        <tbody>
          {trades.map((trade, i) => (
            <tr key={i} className="border-b border-border/50 hover:bg-muted/30">
              <td className="px-3 py-1.5 font-mono text-muted-foreground">{i + 1}</td>
              <td className="px-3 py-1.5">
                <div className="font-mono">{formatCurrency(trade.entry_price)}</div>
                <div className="text-[10px] text-muted-foreground">{trade.entry_time}</div>
              </td>
              <td className="px-3 py-1.5">
                <div className="font-mono">{formatCurrency(trade.exit_price)}</div>
                <div className="text-[10px] text-muted-foreground">{trade.exit_time}</div>
              </td>
              <td className="px-3 py-1.5 text-right font-mono">{trade.quantity.toFixed(4)}</td>
              <td className="px-3 py-1.5 text-right">
                <div className={`font-mono font-medium ${trade.pnl >= 0 ? 'text-success' : 'text-danger'}`}>
                  {trade.pnl >= 0 ? '+' : ''}{formatCurrency(trade.pnl)}
                </div>
                <div className={`text-[10px] ${trade.pnl_pct >= 0 ? 'text-success' : 'text-danger'}`}>
                  {trade.pnl_pct >= 0 ? '+' : ''}{formatPercent(trade.pnl_pct)}
                </div>
              </td>
              <td className="px-3 py-1.5">
                <span className={`inline-block rounded px-1.5 py-0.5 text-[10px] font-medium ${
                  trade.exit_reason === 'take_profit'
                    ? 'bg-success/10 text-success'
                    : trade.exit_reason === 'stop_loss'
                      ? 'bg-danger/10 text-danger'
                      : 'bg-muted text-muted-foreground'
                }`}>
                  {trade.exit_reason}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

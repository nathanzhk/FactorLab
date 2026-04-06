import { PortfolioSummary } from './PortfolioSummary'
import { StrategyTreeView } from './StrategyTreeView'
import { BacktestMetrics } from './BacktestMetrics'

export function StatusPanel() {
  return (
    <div className="flex h-full flex-col overflow-y-auto border-l border-border">
      <div className="space-y-5 p-4">
        <PortfolioSummary />
        <div className="border-t border-border" />
        <StrategyTreeView />
        <div className="border-t border-border" />
        <BacktestMetrics />
      </div>
    </div>
  )
}

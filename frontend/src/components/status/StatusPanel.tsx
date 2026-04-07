import { StrategyTreeView } from './StrategyTreeView'
import { BacktestMetrics } from './BacktestMetrics'

export function StatusPanel() {
  return (
    <div className="flex h-full flex-col overflow-y-auto border-r border-border">
      <div className="space-y-5 p-4">
        <BacktestMetrics />
        <div className="border-t border-border" />
        <StrategyTreeView />
      </div>
    </div>
  )
}

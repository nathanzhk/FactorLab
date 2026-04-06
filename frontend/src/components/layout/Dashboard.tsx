import { ChatPanel } from '@/components/chat/ChatPanel'
import { ChartPanel } from '@/components/chart/ChartPanel'
import { StatusPanel } from '@/components/status/StatusPanel'
import { StrategyHistory } from '@/components/history/StrategyHistory'
import { LanguageToggle } from '@/components/common/LanguageToggle'
import { ThemeToggle } from '@/components/common/ThemeToggle'

export function Dashboard() {
  return (
    <div className="flex h-screen flex-col bg-background">
      {/* Top bar */}
      <header className="flex items-center justify-between border-b border-border px-4 py-2">
        <h1 className="text-sm font-bold tracking-tight">QuantCopilot</h1>
        <div className="flex items-center gap-1">
          <LanguageToggle />
          <ThemeToggle />
        </div>
      </header>

      {/* Main 3-panel area */}
      <div className="grid flex-1 grid-cols-[320px_1fr_280px] overflow-hidden min-h-0">
        <ChatPanel />
        <ChartPanel />
        <StatusPanel />
      </div>

      {/* Bottom strategy history */}
      <StrategyHistory />
    </div>
  )
}

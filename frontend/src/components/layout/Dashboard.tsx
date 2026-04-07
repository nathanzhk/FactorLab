import { useState } from 'react'
import { MessageSquare } from 'lucide-react'
import { ChatPanel } from '@/components/chat/ChatPanel'
import { ChartPanel } from '@/components/chart/ChartPanel'
import { StatusPanel } from '@/components/status/StatusPanel'
import { StrategyHistory } from '@/components/history/StrategyHistory'
import { LanguageToggle } from '@/components/common/LanguageToggle'
import { ThemeToggle } from '@/components/common/ThemeToggle'

export function Dashboard() {
  const [isChatOpen, setIsChatOpen] = useState(true)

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

      {/* Main panel area */}
      <div
        className={`grid flex-1 overflow-hidden min-h-0 ${
          isChatOpen
            ? 'grid-cols-[280px_1fr_320px]'
            : 'grid-cols-[280px_1fr_auto]'
        }`}
      >
        <StatusPanel />
        <ChartPanel />
        {isChatOpen ? (
          <ChatPanel onCollapse={() => setIsChatOpen(false)} />
        ) : (
          <button
            onClick={() => setIsChatOpen(true)}
            className="flex items-center justify-center border-l border-border px-1.5 text-muted-foreground transition-colors hover:bg-accent hover:text-accent-foreground"
            title="Open chat"
          >
            <MessageSquare className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Bottom strategy history */}
      <StrategyHistory />
    </div>
  )
}

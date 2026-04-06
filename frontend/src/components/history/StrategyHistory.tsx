import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { Plus, History } from 'lucide-react'
import { useStrategyStore } from '@/stores/strategyStore'
import { useBacktestStore } from '@/stores/backtestStore'
import { useChatStore } from '@/stores/chatStore'
import { getLatestBacktest } from '@/services/api'
import { cn } from '@/lib/utils'

export function StrategyHistory() {
  const { t } = useTranslation()
  const strategies = useStrategyStore((s) => s.savedStrategies)
  const selectedId = useStrategyStore((s) => s.selectedStrategyId)
  const loadStrategy = useStrategyStore((s) => s.loadStrategy)
  const fetchHistory = useStrategyStore((s) => s.fetchHistory)
  const clearMessages = useChatStore((s) => s.clearMessages)
  const startSession = useChatStore((s) => s.startSession)
  const resetStrategy = useStrategyStore((s) => s.reset)
  const resetBacktest = useBacktestStore((s) => s.reset)

  useEffect(() => {
    fetchHistory()
  }, [fetchHistory])

  const handleSelect = async (id: number) => {
    await loadStrategy(id)
    // Load latest backtest results if available
    try {
      const run = await getLatestBacktest(id)
      if (run?.result) {
        useBacktestStore.getState().setResult(run.result)
      } else {
        resetBacktest()
      }
    } catch {
      resetBacktest()
    }
  }

  const handleNew = () => {
    resetStrategy()
    resetBacktest()
    clearMessages()
    startSession()
  }

  return (
    <div className="flex items-center gap-2 border-t border-border px-4 py-2 overflow-x-auto">
      <History className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
      <span className="shrink-0 text-xs font-medium text-muted-foreground">
        {t('history.title')}:
      </span>
      <div className="flex items-center gap-1.5 overflow-x-auto">
        {strategies.map((s) => (
          <button
            key={s.id}
            onClick={() => handleSelect(s.id)}
            className={cn(
              'shrink-0 rounded-md border px-2.5 py-1 text-xs transition-colors',
              selectedId === s.id
                ? 'border-primary bg-primary/10 text-primary'
                : 'border-border text-muted-foreground hover:bg-accent',
            )}
          >
            {s.user_text.length > 30
              ? s.user_text.substring(0, 30) + '...'
              : s.user_text}
          </button>
        ))}
        {strategies.length === 0 && (
          <span className="text-xs text-muted-foreground">{t('history.empty')}</span>
        )}
      </div>
      <button
        onClick={handleNew}
        className="ml-auto flex shrink-0 items-center gap-1 rounded-md border border-dashed border-border px-2.5 py-1 text-xs text-muted-foreground transition-colors hover:bg-accent"
      >
        <Plus className="h-3 w-3" />
        {t('history.new')}
      </button>
    </div>
  )
}

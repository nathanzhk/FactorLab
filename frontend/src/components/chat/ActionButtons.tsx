import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Check, Play, Loader2 } from 'lucide-react'
import { useChatStore } from '@/stores/chatStore'
import { useStrategyStore } from '@/stores/strategyStore'
import { BacktestConfigPopover } from '@/components/common/BacktestConfigPopover'

export function ActionButtons() {
  const { t } = useTranslation()
  const sessionId = useChatStore((s) => s.sessionId)
  const isStreaming = useChatStore((s) => s.isStreaming)
  const buyTree = useStrategyStore((s) => s.buyTree)
  const sellTree = useStrategyStore((s) => s.sellTree)
  const finalize = useStrategyStore((s) => s.finalize)
  const [isFinalizing, setIsFinalizing] = useState(false)
  const [showBacktest, setShowBacktest] = useState(false)

  const selectedStrategyId = useStrategyStore((s) => s.selectedStrategyId)
  const canFinalize = sessionId && buyTree && sellTree && !isStreaming
  const canBacktest = (buyTree && sellTree) || selectedStrategyId

  const handleFinalize = async () => {
    if (!sessionId) return
    setIsFinalizing(true)
    await finalize(sessionId)
    setIsFinalizing(false)
  }

  return (
    <div className="flex gap-2 border-t border-border px-3 py-2">
      <button
        onClick={handleFinalize}
        disabled={!canFinalize || isFinalizing}
        className="flex flex-1 items-center justify-center gap-1.5 rounded-md border border-border px-3 py-1.5 text-xs font-medium transition-colors hover:bg-accent disabled:opacity-50"
      >
        {isFinalizing ? (
          <Loader2 className="h-3.5 w-3.5 animate-spin" />
        ) : (
          <Check className="h-3.5 w-3.5" />
        )}
        {t('chat.finalize')}
      </button>
      <div className="relative flex-1">
        <button
          onClick={() => setShowBacktest(!showBacktest)}
          disabled={!canBacktest}
          className="flex w-full items-center justify-center gap-1.5 rounded-md bg-primary px-3 py-1.5 text-xs font-medium text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5" />
          {t('chat.runBacktest')}
        </button>
        {showBacktest && (
          <BacktestConfigPopover onClose={() => setShowBacktest(false)} />
        )}
      </div>
    </div>
  )
}

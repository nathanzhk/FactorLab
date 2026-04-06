import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { Plus } from 'lucide-react'
import { useChatStore } from '@/stores/chatStore'
import { useStrategyStore } from '@/stores/strategyStore'
import { MessageList } from './MessageList'
import { ChatInput } from './ChatInput'
import { ActionButtons } from './ActionButtons'

export function ChatPanel() {
  const { t } = useTranslation()
  const sessionId = useChatStore((s) => s.sessionId)
  const startSession = useChatStore((s) => s.startSession)
  const clearMessages = useChatStore((s) => s.clearMessages)
  const isStreaming = useChatStore((s) => s.isStreaming)
  const resetStrategy = useStrategyStore((s) => s.reset)

  // Auto-refresh strategy state after each stream ends
  const fetchSessionState = useStrategyStore((s) => s.fetchSessionState)
  useEffect(() => {
    if (!isStreaming && sessionId) {
      fetchSessionState(sessionId)
    }
  }, [isStreaming, sessionId, fetchSessionState])

  // Start session on mount
  useEffect(() => {
    if (!sessionId) {
      startSession()
    }
  }, [sessionId, startSession])

  const handleNewSession = () => {
    clearMessages()
    resetStrategy()
    startSession()
  }

  return (
    <div className="flex h-full min-h-0 flex-col border-r border-border">
      <div className="flex items-center justify-between border-b border-border px-4 py-2.5">
        <span className="text-sm font-medium">{t('app.title')}</span>
        <button
          onClick={handleNewSession}
          className="flex items-center gap-1 rounded-md px-2 py-1 text-xs text-muted-foreground transition-colors hover:bg-accent hover:text-accent-foreground"
        >
          <Plus className="h-3.5 w-3.5" />
          {t('chat.newSession')}
        </button>
      </div>
      <MessageList />
      <ChatInput />
      <ActionButtons />
    </div>
  )
}

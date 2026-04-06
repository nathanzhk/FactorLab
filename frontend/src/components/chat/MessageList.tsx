import { useEffect, useRef } from 'react'
import { useChatStore } from '@/stores/chatStore'
import { MessageBubble } from './MessageBubble'

export function MessageList() {
  const messages = useChatStore((s) => s.messages)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="flex-1 overflow-y-auto py-2">
      {messages.length === 0 && (
        <div className="flex h-full items-center justify-center px-4 text-center text-sm text-muted-foreground">
          Describe a trading strategy to get started.
          <br />
          e.g. "Buy BTC when RSI drops below 30 and SMA(20) crosses above SMA(50)"
        </div>
      )}
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} />
      ))}
      <div ref={bottomRef} />
    </div>
  )
}

import type { ChatMessage } from '@/types'
import { cn } from '@/lib/utils'
import { GitBranch, AlertCircle } from 'lucide-react'

interface Props {
  message: ChatMessage
}

export function MessageBubble({ message }: Props) {
  if (message.role === 'strategy_update') {
    return (
      <div className="mx-3 my-2 flex items-start gap-2 rounded-md border border-primary/30 bg-primary/5 p-3 text-sm">
        <GitBranch className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
        <span className="text-foreground/80">{message.content}</span>
      </div>
    )
  }

  if (message.role === 'error') {
    return (
      <div className="mx-3 my-2 flex items-start gap-2 rounded-md border border-danger/30 bg-danger/5 p-3 text-sm">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-danger" />
        <span className="text-danger">{message.content}</span>
      </div>
    )
  }

  const isUser = message.role === 'user'

  return (
    <div className={cn('flex px-3 py-1.5', isUser ? 'justify-end' : 'justify-start')}>
      <div
        className={cn(
          'max-w-[85%] rounded-lg px-3 py-2 text-sm leading-relaxed whitespace-pre-wrap',
          isUser
            ? 'bg-primary text-primary-foreground'
            : 'bg-secondary text-secondary-foreground',
        )}
      >
        {message.content}
        {!isUser && message.content === '' && (
          <span className="inline-block h-4 w-1 animate-pulse bg-foreground/50" />
        )}
      </div>
    </div>
  )
}

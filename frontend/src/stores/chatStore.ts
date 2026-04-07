import { create } from 'zustand'
import type { ChatMessage } from '@/types'
import { startChatSession, streamChat } from '@/services/api'
import { useStrategyStore } from '@/stores/strategyStore'

interface ChatState {
  sessionId: string | null
  messages: ChatMessage[]
  isStreaming: boolean
  error: string | null

  startSession: () => Promise<void>
  sendMessage: (text: string) => Promise<void>
  addMessage: (msg: ChatMessage) => void
  clearMessages: () => void
}

let msgCounter = 0
function makeId() {
  return `msg-${Date.now()}-${++msgCounter}`
}

let chatAbortController: AbortController | null = null

export const useChatStore = create<ChatState>((set, get) => ({
  sessionId: null,
  messages: [],
  isStreaming: false,
  error: null,

  startSession: async () => {
    try {
      const { session_id } = await startChatSession()
      set({ sessionId: session_id, messages: [], error: null })
    } catch (e) {
      set({ error: (e as Error).message })
    }
  },

  sendMessage: async (text: string) => {
    const { sessionId } = get()
    if (!sessionId || get().isStreaming) return

    // Add user message
    const userMsg: ChatMessage = {
      id: makeId(),
      role: 'user',
      content: text,
      timestamp: Date.now(),
    }
    chatAbortController?.abort()
    chatAbortController = new AbortController()
    const { signal } = chatAbortController

    set((s) => ({ messages: [...s.messages, userMsg], isStreaming: true, error: null }))

    // Create placeholder for assistant response
    const assistantId = makeId()
    const assistantMsg: ChatMessage = {
      id: assistantId,
      role: 'assistant',
      content: '',
      timestamp: Date.now(),
    }
    set((s) => ({ messages: [...s.messages, assistantMsg] }))

    try {
      for await (const event of streamChat(sessionId, text, signal)) {
        const { type, content } = event

        if (type === 'message' || type === 'thinking') {
          // Append to current assistant message
          set((s) => ({
            messages: s.messages.map((m) =>
              m.id === assistantId ? { ...m, content: m.content + content } : m,
            ),
          }))
        } else if (type === 'strategy_update') {
          // Update strategy store with tree data from SSE
          try {
            const treeData = JSON.parse(content)
            useStrategyStore.setState({
              buyTree: treeData.buy_tree ?? null,
              sellTree: treeData.sell_tree ?? null,
              activeSide: treeData.active_side ?? 'buy',
            })
          } catch {
            // skip malformed strategy data
          }
          // Insert strategy update card
          const updateMsg: ChatMessage = {
            id: makeId(),
            role: 'strategy_update',
            content,
            timestamp: Date.now(),
          }
          set((s) => ({ messages: [...s.messages, updateMsg] }))
        } else if (type === 'error') {
          const errorMsg: ChatMessage = {
            id: makeId(),
            role: 'error',
            content,
            timestamp: Date.now(),
          }
          set((s) => ({ messages: [...s.messages, errorMsg] }))
        }
      }
    } catch (e) {
      if ((e as Error).name !== 'AbortError') {
        set({ error: (e as Error).message })
      }
    } finally {
      set({ isStreaming: false })
    }
  },

  addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),

  clearMessages: () => {
    chatAbortController?.abort()
    chatAbortController = null
    set({ messages: [], sessionId: null, isStreaming: false, error: null })
  },
}))

import { create } from 'zustand'
import type { Strategy } from '@/types'
import { getSessionState, getStrategyHistory, finalizeStrategy, getStrategy } from '@/services/api'

interface StrategyState {
  buyTree: Record<string, unknown> | null
  sellTree: Record<string, unknown> | null
  activeSide: string
  savedStrategies: Strategy[]
  selectedStrategyId: number | null
  isLoading: boolean

  fetchSessionState: (sessionId: string) => Promise<void>
  fetchHistory: () => Promise<void>
  finalize: (sessionId: string) => Promise<Strategy | null>
  selectStrategy: (id: number | null) => void
  loadStrategy: (id: number) => Promise<void>
  reset: () => void
}

export const useStrategyStore = create<StrategyState>((set) => ({
  buyTree: null,
  sellTree: null,
  activeSide: 'buy',
  savedStrategies: [],
  selectedStrategyId: null,
  isLoading: false,

  fetchSessionState: async (sessionId) => {
    try {
      const state = await getSessionState(sessionId)
      set({
        buyTree: state.buy_tree,
        sellTree: state.sell_tree,
        activeSide: state.active_side,
      })
    } catch {
      // silently fail — state will refresh on next poll
    }
  },

  fetchHistory: async () => {
    set({ isLoading: true })
    try {
      const strategies = await getStrategyHistory()
      set({ savedStrategies: strategies })
    } catch {
      // silently fail
    } finally {
      set({ isLoading: false })
    }
  },

  finalize: async (sessionId) => {
    try {
      const strategy = await finalizeStrategy(sessionId)
      set((s) => ({
        savedStrategies: [strategy, ...s.savedStrategies],
        selectedStrategyId: strategy.id,
      }))
      return strategy
    } catch {
      return null
    }
  },

  selectStrategy: (id) => set({ selectedStrategyId: id }),

  loadStrategy: async (id) => {
    set({ isLoading: true })
    try {
      const strategy = await getStrategy(id)
      const config = strategy.parsed_config
      set({
        buyTree: (config.buy_tree as Record<string, unknown>) ?? null,
        sellTree: (config.sell_tree as Record<string, unknown>) ?? null,
        selectedStrategyId: strategy.id,
      })
    } catch {
      // silently fail
    } finally {
      set({ isLoading: false })
    }
  },

  reset: () =>
    set({
      buyTree: null,
      sellTree: null,
      activeSide: 'buy',
      selectedStrategyId: null,
    }),
}))

import { create } from 'zustand'
import type { BacktestRequest, BacktestResult, TradeRecord, EquityPoint, CandlestickData, TradeMarker } from '@/types'
import { streamBacktest } from '@/services/api'

function tradeToMarkers(trade: TradeRecord): TradeMarker[] {
  const markers: TradeMarker[] = []
  markers.push({
    time: trade.entry_time,
    position: 'belowBar',
    color: '#22c55e',
    shape: 'arrowUp',
    text: `Buy ${trade.quantity.toFixed(4)}`,
    price: trade.entry_price,
  })
  markers.push({
    time: trade.exit_time,
    position: 'aboveBar',
    color: '#ef4444',
    shape: 'arrowDown',
    text: `${trade.exit_reason} ${trade.pnl >= 0 ? '+' : ''}${trade.pnl.toFixed(2)}`,
    price: trade.exit_price,
  })
  return markers
}

interface BacktestState {
  status: 'idle' | 'running' | 'completed' | 'failed'
  progress: number
  result: BacktestResult | null
  trades: TradeRecord[]
  equityCurve: EquityPoint[]
  candles: CandlestickData[]
  markers: TradeMarker[]
  error: string | null

  setStatus: (status: BacktestState['status']) => void
  setProgress: (progress: number) => void
  setResult: (result: BacktestResult) => void
  addTrade: (trade: TradeRecord) => void
  addMarker: (marker: TradeMarker) => void
  setCandles: (candles: CandlestickData[]) => void
  setEquityCurve: (curve: EquityPoint[]) => void
  setError: (error: string) => void
  reset: () => void
  runBacktest: (request: BacktestRequest) => Promise<void>
  loadResult: (result: BacktestResult, candles: CandlestickData[]) => void
}

let backtestAbortController: AbortController | null = null

export const useBacktestStore = create<BacktestState>((set, get) => ({
  status: 'idle',
  progress: 0,
  result: null,
  trades: [],
  equityCurve: [],
  candles: [],
  markers: [],
  error: null,

  setStatus: (status) => set({ status }),
  setProgress: (progress) => set({ progress }),
  setResult: (result) =>
    set({
      result,
      trades: result.trades,
      equityCurve: result.equity_curve,
      status: 'completed',
      progress: 100,
    }),
  addTrade: (trade) => set((s) => ({ trades: [...s.trades, trade] })),
  addMarker: (marker) => set((s) => ({ markers: [...s.markers, marker] })),
  setCandles: (candles) => set({ candles }),
  setEquityCurve: (curve) => set({ equityCurve: curve }),
  setError: (error) => set({ error, status: 'failed' }),
  reset: () => {
    backtestAbortController?.abort()
    backtestAbortController = null
    set({
      status: 'idle',
      progress: 0,
      result: null,
      trades: [],
      equityCurve: [],
      candles: [],
      markers: [],
      error: null,
    })
  },

  runBacktest: async (request: BacktestRequest) => {
    const { reset, setStatus, setProgress, setCandles, setResult, setError } = get()
    reset()
    backtestAbortController = new AbortController()
    const { signal } = backtestAbortController
    setStatus('running')

    try {
      for await (const event of streamBacktest(request, signal)) {
        let content: unknown = event.content
        if (typeof content === 'string') {
          try { content = JSON.parse(content) } catch { /* use raw string */ }
        }

        switch (event.type) {
          case 'candles':
            setCandles(content)
            break
          case 'progress':
            setProgress(content.percent)
            break
          case 'trade': {
            const trade = content as TradeRecord
            const markers = tradeToMarkers(trade)
            set((s) => ({
              trades: [...s.trades, trade],
              markers: [...s.markers, ...markers],
            }))
            break
          }
          case 'result':
            setResult(content as BacktestResult)
            break
          case 'error':
            setError(typeof content === 'string' ? content : JSON.stringify(content))
            break
        }
      }
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') return
      setError(err instanceof Error ? err.message : 'Backtest failed')
    }
  },

  loadResult: (result, candles) => {
    const markers: TradeMarker[] = []
    for (const trade of result.trades) {
      markers.push(...tradeToMarkers(trade))
    }
    set({
      status: 'completed',
      progress: 100,
      result,
      trades: result.trades,
      equityCurve: result.equity_curve,
      candles,
      markers,
      error: null,
    })
  },
}))

import { create } from 'zustand'
import type { BacktestResult, TradeRecord, EquityPoint, CandlestickData, TradeMarker } from '@/types'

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
}

export const useBacktestStore = create<BacktestState>((set) => ({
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
  reset: () =>
    set({
      status: 'idle',
      progress: 0,
      result: null,
      trades: [],
      equityCurve: [],
      candles: [],
      markers: [],
      error: null,
    }),
}))

import { useState, useRef, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { BarChart3 } from 'lucide-react'
import type { IChartApi } from 'lightweight-charts'
import { useBacktestStore } from '@/stores/backtestStore'
import { CandlestickChart } from './CandlestickChart'
import { EquityCurve } from './EquityCurve'
import { TradeHistory } from './TradeHistory'

type Tab = 'chart' | 'trades'

export function ChartPanel() {
  const { t } = useTranslation()
  const candles = useBacktestStore((s) => s.candles)
  const equityCurve = useBacktestStore((s) => s.equityCurve)
  const hasData = candles.length > 0
  const [activeTab, setActiveTab] = useState<Tab>('chart')

  const candleChartRef = useRef<IChartApi | null>(null)
  const equityChartRef = useRef<IChartApi | null>(null)
  const isSyncing = useRef(false)

  const syncTimeScales = useCallback((source: IChartApi, target: IChartApi) => {
    source.timeScale().subscribeVisibleLogicalRangeChange((range) => {
      if (isSyncing.current || !range) return
      isSyncing.current = true
      target.timeScale().setVisibleLogicalRange(range)
      isSyncing.current = false
    })
  }, [])

  const onCandleChartReady = useCallback((chart: IChartApi) => {
    candleChartRef.current = chart
    if (equityChartRef.current) {
      syncTimeScales(chart, equityChartRef.current)
      syncTimeScales(equityChartRef.current, chart)
    }
  }, [syncTimeScales])

  const onEquityChartReady = useCallback((chart: IChartApi) => {
    equityChartRef.current = chart
    if (candleChartRef.current) {
      syncTimeScales(candleChartRef.current, chart)
      syncTimeScales(chart, candleChartRef.current)
    }
  }, [syncTimeScales])

  if (!hasData) {
    return (
      <div className="flex h-full flex-col items-center justify-center border-l border-border text-muted-foreground">
        <BarChart3 className="mb-3 h-12 w-12 opacity-30" />
        <p className="text-sm">{t('chart.empty')}</p>
      </div>
    )
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: 'chart', label: t('chart.tabChart') },
    { key: 'trades', label: t('chart.tabTrades') },
  ]

  return (
    <div className="flex h-full flex-col border-l border-border">
      {/* Tab bar */}
      <div className="flex items-center gap-0 border-b border-border">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 text-xs font-medium transition-colors ${
              activeTab === tab.key
                ? 'border-b-2 border-primary text-foreground'
                : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {activeTab === 'chart' && (
        <div className="flex flex-1 flex-col min-h-0">
          <div className="flex items-center border-b border-border px-4 py-2">
            <span className="text-xs font-medium text-muted-foreground">
              {t('chart.candlestick')}
            </span>
          </div>
          <div className="flex-1 min-h-0">
            <CandlestickChart onTimeScaleReady={onCandleChartReady} />
          </div>
          {equityCurve.length > 0 && (
            <>
              <div className="flex items-center border-t border-b border-border px-4 py-2">
                <span className="text-xs font-medium text-muted-foreground">
                  {t('chart.equity')}
                </span>
              </div>
              <div className="h-[160px] shrink-0">
                <EquityCurve onTimeScaleReady={onEquityChartReady} />
              </div>
            </>
          )}
        </div>
      )}

      {activeTab === 'trades' && (
        <div className="flex-1 min-h-0">
          <TradeHistory />
        </div>
      )}
    </div>
  )
}

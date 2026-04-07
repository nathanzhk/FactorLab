import { useEffect, useRef, useCallback } from 'react'
import { createChart, type IChartApi, type ISeriesApi, ColorType, CandlestickSeries, createSeriesMarkers } from 'lightweight-charts'
import { useBacktestStore } from '@/stores/backtestStore'
import { useTheme } from '@/components/common/ThemeProvider'

interface CandlestickChartProps {
  onTimeScaleReady?: (chart: IChartApi) => void
}

export function CandlestickChart({ onTimeScaleReady }: CandlestickChartProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const seriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null)
  const markersRef = useRef<ReturnType<typeof createSeriesMarkers> | null>(null)
  const candles = useBacktestStore((s) => s.candles)
  const markers = useBacktestStore((s) => s.markers)
  const { theme } = useTheme()

  const onTimeScaleReadyRef = useRef(onTimeScaleReady)
  onTimeScaleReadyRef.current = onTimeScaleReady

  const toChartTime = useCallback(
    (t: string) =>
      Math.floor(new Date(t).getTime() / 1000) as unknown as import('lightweight-charts').Time,
    [],
  )

  useEffect(() => {
    if (!containerRef.current) return

    const isDark = theme === 'dark'

    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: 'transparent' },
        textColor: isDark ? '#9ca3af' : '#6b7280',
        fontSize: 11,
      },
      grid: {
        vertLines: { color: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.06)' },
        horzLines: { color: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.06)' },
      },
      crosshair: {
        vertLine: { labelBackgroundColor: isDark ? '#374151' : '#e5e7eb' },
        horzLine: { labelBackgroundColor: isDark ? '#374151' : '#e5e7eb' },
      },
      rightPriceScale: {
        borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)',
      },
      timeScale: {
        borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)',
        timeVisible: true,
      },
    })

    const series = chart.addSeries(CandlestickSeries, {
      upColor: '#22c55e',
      downColor: '#ef4444',
      borderDownColor: '#ef4444',
      borderUpColor: '#22c55e',
      wickDownColor: '#ef4444',
      wickUpColor: '#22c55e',
    })

    chartRef.current = chart
    seriesRef.current = series

    onTimeScaleReadyRef.current?.(chart)

    const observer = new ResizeObserver((entries) => {
      for (const entry of entries) {
        chart.applyOptions({
          width: entry.contentRect.width,
          height: entry.contentRect.height,
        })
      }
    })
    observer.observe(containerRef.current)

    return () => {
      observer.disconnect()
      chartRef.current = null
      seriesRef.current = null
      markersRef.current = null
      chart.remove()
    }
  }, [theme])

  useEffect(() => {
    if (!chartRef.current || !seriesRef.current || candles.length === 0) return

    seriesRef.current.setData(
      candles.map((c) => ({
        time: toChartTime(c.time),
        open: c.open,
        high: c.high,
        low: c.low,
        close: c.close,
      })),
    )

    if (markers.length > 0) {
      const mapped = markers.map((m) => ({
        time: toChartTime(m.time),
        position: m.position,
        color: m.color,
        shape: m.shape,
        text: m.text,
      }))
      if (markersRef.current) {
        markersRef.current.setMarkers(mapped)
      } else {
        markersRef.current = createSeriesMarkers(seriesRef.current, mapped)
      }
    }

    chartRef.current?.timeScale().fitContent()
  }, [candles, markers, toChartTime])

  return <div ref={containerRef} className="h-full w-full" />
}

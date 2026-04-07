import { useEffect, useRef, useCallback } from 'react'
import { createChart, type IChartApi, type ISeriesApi, ColorType, AreaSeries } from 'lightweight-charts'
import { useBacktestStore } from '@/stores/backtestStore'
import { useTheme } from '@/components/common/ThemeProvider'

interface EquityCurveProps {
  onTimeScaleReady?: (chart: IChartApi) => void
}

export function EquityCurve({ onTimeScaleReady }: EquityCurveProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const seriesRef = useRef<ISeriesApi<'Area'> | null>(null)
  const equityCurve = useBacktestStore((s) => s.equityCurve)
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

    const series = chart.addSeries(AreaSeries, {
      lineColor: '#6366f1',
      lineWidth: 2,
      topColor: 'rgba(99, 102, 241, 0.3)',
      bottomColor: 'rgba(99, 102, 241, 0.0)',
      priceFormat: { type: 'custom', formatter: (v: number) => `$${(v / 1000).toFixed(1)}k` },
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
      chart.remove()
    }
  }, [theme])

  useEffect(() => {
    if (!seriesRef.current || equityCurve.length === 0) return

    seriesRef.current.setData(
      equityCurve.map((p) => ({
        time: toChartTime(p.time),
        value: p.value,
      })),
    )

    chartRef.current?.timeScale().fitContent()
  }, [equityCurve, toChartTime])

  return <div ref={containerRef} className="h-full w-full" />
}

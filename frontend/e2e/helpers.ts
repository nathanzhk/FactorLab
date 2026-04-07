import type { Page } from '@playwright/test'

// SSE helper: format events as SSE data lines
function sseEvent(data: { type: string; content: string }): string {
  return `data: ${JSON.stringify(data)}\n\n`
}

// Mock all backend API routes with realistic responses
export async function mockAllAPIs(page: Page) {
  // POST /api/agent/chat/start -> session_id
  await page.route('**/api/agent/chat/start', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ session_id: 'test-session-001' }),
    })
  })

  // GET /api/agent/chat/:id/state -> session state with trees
  // State endpoint returns raw trees (no root wrapper) matching real backend format
  await page.route('**/api/agent/chat/*/state', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        buy_tree: {
          id: 'buy-1',
          operator: '<',
          indicator: { type: 'RSIIndicator', params: { period: 14 } },
          output: 'rsi_14',
          threshold: 30,
        },
        sell_tree: {
          id: 'sell-1',
          operator: '>',
          indicator: { type: 'RSIIndicator', params: { period: 14 } },
          output: 'rsi_14',
          threshold: 70,
        },
        active_side: 'buy',
        message_count: 2,
      }),
    })
  })

  // POST /api/agent/chat/:id -> SSE stream of chat messages
  await page.route('**/api/agent/chat/test-session-*', async (route, request) => {
    if (request.method() !== 'POST') return route.fallback()
    // Skip if this is a sub-path like /state or /finalize
    const url = request.url()
    if (url.includes('/state') || url.includes('/finalize')) return route.fallback()

    const body =
      sseEvent({ type: 'thinking', content: 'Analyzing your strategy...' }) +
      sseEvent({ type: 'message', content: 'I understand you want an RSI-based strategy. ' }) +
      sseEvent({ type: 'message', content: 'Buy when RSI < 30, sell when RSI > 70.' }) +
      sseEvent({
        type: 'strategy_update',
        content: JSON.stringify({
          buy_tree: { id: 'b1', operator: '<', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 30 },
          sell_tree: { id: 's1', operator: '>', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 70 },
          active_side: 'buy',
        }),
      }) +
      'data: [DONE]\n\n'

    await route.fulfill({
      status: 200,
      contentType: 'text/event-stream',
      body,
    })
  })

  // POST /api/agent/chat/:id/finalize -> saved strategy
  await page.route('**/api/agent/chat/*/finalize', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        id: 1,
        user_text: 'Buy when RSI < 30, sell when RSI > 70',
        parsed_config: {
          buy_tree: { root: { operator: '<', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 30 } },
          sell_tree: { root: { operator: '>', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 70 } },
          symbol: 'BTCUSDT',
          timeframe: '1d',
          commission_rate: 0.001,
          slippage_rate: 0.0005,
        },
        created_at: '2026-04-06T10:00:00Z',
      }),
    })
  })

  // GET /api/strategy/history -> list of saved strategies
  await page.route('**/api/strategy/history*', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify([
        {
          id: 1,
          user_text: 'Buy when RSI < 30, sell when RSI > 70',
          parsed_config: {
            buy_tree: { root: { operator: '<', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 30 } },
            sell_tree: { root: { operator: '>', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 70 } },
          },
          created_at: '2026-04-06T10:00:00Z',
        },
        {
          id: 2,
          user_text: 'MACD crossover strategy with EMA filter',
          parsed_config: {
            buy_tree: { root: { operator: '>', indicator: { type: 'MACDIndicator', params: {} }, output: 'macd_hist', threshold: 0 } },
            sell_tree: { root: { operator: '<', indicator: { type: 'MACDIndicator', params: {} }, output: 'macd_hist', threshold: 0 } },
          },
          created_at: '2026-04-05T09:00:00Z',
        },
      ]),
    })
  })

  // GET /api/strategy/:id -> single strategy
  await page.route(/\/api\/strategy\/\d+$/, async (route) => {
    const url = route.request().url()
    const id = parseInt(url.split('/').pop()!)
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        id,
        user_text: id === 1 ? 'Buy when RSI < 30, sell when RSI > 70' : 'MACD crossover strategy with EMA filter',
        parsed_config: {
          buy_tree: { root: { operator: '<', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 30 } },
          sell_tree: { root: { operator: '>', indicator: { type: 'RSIIndicator', params: { period: 14 } }, output: 'rsi_14', threshold: 70 } },
        },
        created_at: '2026-04-06T10:00:00Z',
      }),
    })
  })

  // GET /api/backtest/strategy/:id/latest -> latest backtest run
  await page.route('**/api/backtest/strategy/*/latest', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        id: 1,
        strategy_id: 1,
        status: 'completed',
        result: makeMockBacktestResult(),
        error_message: null,
        created_at: '2026-04-06T10:30:00Z',
      }),
    })
  })

  // POST /api/backtest/run -> SSE stream of backtest events
  await page.route('**/api/backtest/run', async (route) => {
    const candles = makeMockCandles()
    const trades = makeMockTrades()
    const result = makeMockBacktestResult()

    let body = sseEvent({ type: 'candles', content: JSON.stringify(candles) })
    body += sseEvent({ type: 'progress', content: JSON.stringify({ percent: 25, bar: 25 }) })
    body += sseEvent({ type: 'trade', content: JSON.stringify(trades[0]) })
    body += sseEvent({ type: 'progress', content: JSON.stringify({ percent: 50, bar: 50 }) })
    body += sseEvent({ type: 'trade', content: JSON.stringify(trades[1]) })
    body += sseEvent({ type: 'progress', content: JSON.stringify({ percent: 75, bar: 75 }) })
    body += sseEvent({ type: 'progress', content: JSON.stringify({ percent: 100, bar: 100 }) })
    body += sseEvent({ type: 'result', content: JSON.stringify(result) })
    body += 'data: [DONE]\n\n'

    await route.fulfill({
      status: 200,
      contentType: 'text/event-stream',
      body,
    })
  })
}

function makeMockCandles() {
  const candles = []
  const base = 40000
  for (let i = 0; i < 100; i++) {
    const date = new Date(2024, 0, 1 + i)
    const open = base + Math.random() * 5000
    const close = open + (Math.random() - 0.5) * 2000
    candles.push({
      time: date.toISOString().split('T')[0],
      open: +open.toFixed(2),
      high: +Math.max(open, close, open + Math.random() * 1000).toFixed(2),
      low: +Math.min(open, close, open - Math.random() * 1000).toFixed(2),
      close: +close.toFixed(2),
      volume: Math.floor(Math.random() * 10000),
    })
  }
  return candles
}

function makeMockTrades() {
  return [
    {
      entry_price: 40500,
      exit_price: 42000,
      entry_time: '2024-01-15',
      exit_time: '2024-01-25',
      quantity: 0.2469,
      pnl: 370.5,
      pnl_pct: 3.7,
      exit_reason: 'signal' as const,
    },
    {
      entry_price: 39800,
      exit_price: 41500,
      entry_time: '2024-02-10',
      exit_time: '2024-02-20',
      quantity: 0.2513,
      pnl: 427.21,
      pnl_pct: 4.27,
      exit_reason: 'signal' as const,
    },
  ]
}

function makeMockBacktestResult() {
  return {
    total_return: 15.5,
    annualized_return: 22.3,
    max_drawdown: -8.2,
    sharpe_ratio: 1.85,
    win_rate: 65.0,
    profit_factor: 2.1,
    total_trades: 2,
    trades: makeMockTrades(),
    equity_curve: [
      { time: '2024-01-01', value: 10000 },
      { time: '2024-01-15', value: 10200 },
      { time: '2024-01-25', value: 10570.5 },
      { time: '2024-02-10', value: 10400 },
      { time: '2024-02-20', value: 10827.21 },
      { time: '2024-03-01', value: 11550 },
    ],
  }
}

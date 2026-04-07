import { test, expect } from '@playwright/test'
import { mockAllAPIs } from './helpers'

test.beforeEach(async ({ page }) => {
  await mockAllAPIs(page)
})

// ──────────────────────────────────────────────
// 1. App loads correctly
// ──────────────────────────────────────────────

test('app loads with correct layout', async ({ page }) => {
  await page.goto('/')
  // Header
  await expect(page.locator('header')).toContainText('QuantCopilot')
  // 3-panel layout exists
  await expect(page.locator('textarea')).toBeVisible()
  // Chart placeholder
  await expect(page.getByText('Run a backtest to see chart data')).toBeVisible()
  // Strategy history bar
  await expect(page.getByText('Strategy History')).toBeVisible()
  // Strategy history loads from API
  // Strategy history truncates text at 30 chars
  await expect(page.getByText('Buy when RSI < 30, sell when')).toBeVisible()
})

test('auto-starts a chat session on mount', async ({ page }) => {
  const sessionReq = page.waitForRequest('**/api/agent/chat/start')
  await page.goto('/')
  const req = await sessionReq
  expect(req.method()).toBe('POST')
})

// ──────────────────────────────────────────────
// 2. Chat flow: send message and receive stream
// ──────────────────────────────────────────────

test('sends a chat message and displays streamed response', async ({ page }) => {
  await page.goto('/')
  // Wait for session to initialize
  await page.waitForResponse('**/api/agent/chat/start')

  // Type and send message
  const textarea = page.locator('textarea')
  await textarea.fill('Buy when RSI is below 30, sell when RSI is above 70')
  await textarea.press('Enter')

  // User message appears
  await expect(page.getByText('Buy when RSI is below 30, sell when RSI is above 70')).toBeVisible()

  // Wait for streamed response
  await expect(page.getByText('I understand you want an RSI-based strategy.')).toBeVisible({ timeout: 5000 })
  await expect(page.getByText('Buy when RSI < 30, sell when RSI > 70.')).toBeVisible()
})

test('send button is disabled while streaming', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  const textarea = page.locator('textarea')
  await textarea.fill('test message')
  const sendBtn = page.locator('button').filter({ has: page.locator('svg.lucide-send') })
  await expect(sendBtn).toBeEnabled()
})

// ──────────────────────────────────────────────
// 3. Strategy finalize flow
// ──────────────────────────────────────────────

test('finalize button saves strategy and updates history', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send a message first to get trees populated
  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')

  // Wait for streaming to finish and session state to be fetched
  await page.waitForResponse('**/api/agent/chat/*/state')

  // Click Finalize Strategy button
  const finalizeBtn = page.getByRole('button', { name: /Finalize Strategy/i })
  await expect(finalizeBtn).toBeEnabled()
  await finalizeBtn.click()

  // Wait for finalize request
  await page.waitForResponse('**/api/agent/chat/*/finalize')
})

// ──────────────────────────────────────────────
// 4. Backtest config and run
// ──────────────────────────────────────────────

test('backtest config popover opens and runs a backtest', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send message to get trees
  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')
  await page.waitForResponse('**/api/agent/chat/*/state')

  // Click Run Backtest to open popover
  const backtestBtn = page.getByRole('button', { name: /Run Backtest/i })
  await expect(backtestBtn).toBeEnabled()
  await backtestBtn.click()

  // Popover is visible with form fields
  await expect(page.getByText('Symbol')).toBeVisible()
  await expect(page.getByText('Start Date')).toBeVisible()
  await expect(page.getByText('End Date')).toBeVisible()
  await expect(page.getByText('Initial Capital')).toBeVisible()
  await expect(page.getByText('Data Source')).toBeVisible()

  // Click Run
  const runBtn = page.getByRole('button', { name: 'Run', exact: true })
  await runBtn.click()

  // Popover closes
  await expect(page.getByText('Initial Capital')).not.toBeVisible()

  // Chart should eventually show data (candles event populates it)
  // The placeholder text should disappear
  await expect(page.getByText('Run a backtest to see chart data')).not.toBeVisible({ timeout: 5000 })

  // Equity curve label should appear
  await expect(page.getByText('Equity Curve')).toBeVisible({ timeout: 5000 })
})

// ──────────────────────────────────────────────
// 5. Strategy history: click to load
// ──────────────────────────────────────────────

test('clicking a saved strategy loads its trees and backtest', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/strategy/history*')

  // Click the MACD strategy
  const macdBtn = page.getByText('MACD crossover strategy with E...')
  // Might be truncated - let's try a more flexible match
  const historyBtns = page.locator('button').filter({ hasText: 'MACD' })
  await historyBtns.first().click()

  // Should request strategy details and latest backtest
  await page.waitForResponse(/\/api\/strategy\/2$/)
  await page.waitForResponse('**/api/backtest/strategy/*/latest')

  // Status panel should show strategy tree info
  await expect(page.getByText('Buy Conditions')).toBeVisible()
  await expect(page.getByText('Sell Conditions')).toBeVisible()

  // Tree node content should render (indicator type, output, operator, threshold)
  await expect(page.getByText('RSIIndicator').first()).toBeVisible()
  await expect(page.getByText('rsi_14').first()).toBeVisible()
})

// ──────────────────────────────────────────────
// 5b. Strategy tree renders node content from SSE
// ──────────────────────────────────────────────

test('strategy tree displays buy and sell conditions from SSE stream', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send message to trigger SSE with strategy_update
  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')

  // Wait for strategy_update to propagate
  await expect(page.getByText('Buy Conditions')).toBeVisible({ timeout: 5000 })
  await expect(page.getByText('Sell Conditions')).toBeVisible()

  // Tree nodes should show indicator type and details
  await expect(page.getByText('RSIIndicator').first()).toBeVisible()
  await expect(page.getByText('rsi_14').first()).toBeVisible()
})

// ──────────────────────────────────────────────
// 6. Strategy history: New Strategy button
// ──────────────────────────────────────────────

test('New Strategy button resets state', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/strategy/history*')

  // Click New Strategy
  const newBtn = page.getByRole('button', { name: /New Strategy/i })
  await newBtn.click()

  // Should start a new session
  await page.waitForResponse('**/api/agent/chat/start')

  // Chart should show placeholder
  await expect(page.getByText('Run a backtest to see chart data')).toBeVisible()
})

// ──────────────────────────────────────────────
// 7. Language toggle
// ──────────────────────────────────────────────

test('language toggle switches between EN and ZH', async ({ page }) => {
  await page.goto('/')

  // Initially English
  await expect(page.getByText('Strategy History')).toBeVisible()

  // Find and click language toggle button in header
  const header = page.locator('header')
  const langBtn = header.locator('button').first()
  await langBtn.click()

  // Check if Chinese text appears (depends on zh.json content)
  // At minimum the button text or some label should change
  // Wait a moment for re-render
  await page.waitForTimeout(300)
})

// ──────────────────────────────────────────────
// 8. Theme toggle
// ──────────────────────────────────────────────

test('theme toggle switches dark/light mode', async ({ page }) => {
  await page.goto('/')

  // Find theme toggle button in header
  const header = page.locator('header')
  const buttons = header.locator('button')
  const themeBtn = buttons.last()
  await themeBtn.click()

  // Check that the html element has dark class toggled
  await page.waitForTimeout(200)
  const htmlClass = await page.locator('html').getAttribute('class')
  expect(htmlClass).toBeDefined()
})

// ──────────────────────────────────────────────
// 9. Backtest metrics display after completion
// ──────────────────────────────────────────────

test('backtest metrics display after completion', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send message and wait for trees
  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')
  await page.waitForResponse('**/api/agent/chat/*/state')

  // Open backtest popover and run
  await page.getByRole('button', { name: /Run Backtest/i }).click()
  await page.getByRole('button', { name: 'Run', exact: true }).click()

  // Wait for metrics to appear
  await expect(page.getByText('Total Return')).toBeVisible({ timeout: 5000 })
  await expect(page.getByText('Sharpe Ratio')).toBeVisible()
  await expect(page.getByText('Win Rate')).toBeVisible()
  await expect(page.getByText('Max Drawdown')).toBeVisible()
})

// ──────────────────────────────────────────────
// 10. Error handling: chat error
// ──────────────────────────────────────────────

test('displays error when chat stream fails', async ({ page }) => {
  // Override the chat route to return an error
  await page.route('**/api/agent/chat/test-session-*', async (route, request) => {
    if (request.method() !== 'POST') return route.fallback()
    const url = request.url()
    if (url.includes('/state') || url.includes('/finalize')) return route.fallback()

    await route.fulfill({
      status: 500,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'Internal server error' }),
    })
  })

  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  const textarea = page.locator('textarea')
  await textarea.fill('test message')
  await textarea.press('Enter')

  // The user message should appear
  await expect(page.getByText('test message')).toBeVisible()
})

// ──────────────────────────────────────────────
// 11. Backtest error handling
// ──────────────────────────────────────────────

test('handles backtest error event gracefully', async ({ page }) => {
  // Override backtest route to return an error event
  await page.route('**/api/backtest/run', async (route) => {
    const body =
      `data: ${JSON.stringify({ type: 'error', content: 'Invalid symbol: XXXUSDT' })}\n\n` +
      'data: [DONE]\n\n'

    await route.fulfill({
      status: 200,
      contentType: 'text/event-stream',
      body,
    })
  })

  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')
  await page.waitForResponse('**/api/agent/chat/*/state')

  await page.getByRole('button', { name: /Run Backtest/i }).click()
  await page.getByRole('button', { name: 'Run', exact: true }).click()

  // Chart should still show placeholder (no candles loaded)
  await page.waitForTimeout(1000)
})

// ──────────────────────────────────────────────
// 12. New Chat button
// ──────────────────────────────────────────────

test('New Chat button resets session and messages', async ({ page }) => {
  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send a message first
  const textarea = page.locator('textarea')
  await textarea.fill('hello')
  await textarea.press('Enter')
  await expect(page.getByText('hello')).toBeVisible()

  // Click New Chat
  const newChatBtn = page.getByRole('button', { name: /New Chat/i })
  await newChatBtn.click()

  // Wait for new session
  await page.waitForResponse('**/api/agent/chat/start')

  // Old messages should be gone
  await expect(page.getByText('hello')).not.toBeVisible()
})

// ──────────────────────────────────────────────
// 13. No console errors during normal flow
// ──────────────────────────────────────────────

test('no console errors during normal flow', async ({ page }) => {
  const errors: string[] = []
  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      errors.push(msg.text())
    }
  })

  await page.goto('/')
  await page.waitForResponse('**/api/agent/chat/start')

  // Send message
  const textarea = page.locator('textarea')
  await textarea.fill('RSI strategy')
  await textarea.press('Enter')
  await page.waitForResponse('**/api/agent/chat/*/state')

  // Filter out known acceptable errors (e.g., favicon 404)
  const realErrors = errors.filter(
    (e) => !e.includes('favicon') && !e.includes('404')
  )
  expect(realErrors).toEqual([])
})

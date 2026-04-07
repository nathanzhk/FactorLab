import type {
  BacktestRequest,
  BacktestRun,
  ChatStartResponse,
  SessionStateResponse,
  Strategy,
} from '@/types'

const BASE = '/api'

async function fetchJSON<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  return res.json()
}

// Agent endpoints
export function startChatSession(): Promise<ChatStartResponse> {
  return fetchJSON('/agent/chat/start', { method: 'POST' })
}

export function getSessionState(
  sessionId: string,
): Promise<SessionStateResponse> {
  return fetchJSON(`/agent/chat/${sessionId}/state`)
}

export function finalizeStrategy(sessionId: string): Promise<Strategy> {
  return fetchJSON(`/agent/chat/${sessionId}/finalize`, { method: 'POST' })
}

// Strategy endpoints
export function getStrategyHistory(
  limit = 20,
  offset = 0,
): Promise<Strategy[]> {
  return fetchJSON(`/strategy/history?limit=${limit}&offset=${offset}`)
}

export function getStrategy(id: number): Promise<Strategy> {
  return fetchJSON(`/strategy/${id}`)
}

// Backtest endpoints
export function getLatestBacktest(strategyId: number): Promise<BacktestRun | null> {
  return fetchJSON(`/backtest/strategy/${strategyId}/latest`)
}

export async function* streamBacktest(
  request: BacktestRequest,
  signal?: AbortSignal,
): AsyncGenerator<{ type: string; content: string }> {
  const res = await fetch(`${BASE}/backtest/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
    signal,
  })

  if (!res.ok) {
    throw new Error(`Backtest stream error: ${res.statusText}`)
  }

  if (!res.body) {
    throw new Error('Backtest stream error: empty response body')
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''

    for (const line of lines) {
      const trimmed = line.trim()
      if (!trimmed.startsWith('data: ')) continue
      const data = trimmed.slice(6)
      if (data === '[DONE]') return
      try {
        yield JSON.parse(data)
      } catch {
        // skip malformed events
      }
    }
  }
}

// SSE streaming for agent chat (POST — can't use EventSource)
export async function* streamChat(
  sessionId: string,
  text: string,
  signal?: AbortSignal,
): AsyncGenerator<{ type: string; content: string }> {
  const res = await fetch(`${BASE}/agent/chat/${sessionId}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
    signal,
  })

  if (!res.ok) {
    throw new Error(`Chat stream error: ${res.statusText}`)
  }

  if (!res.body) {
    throw new Error('Chat stream error: empty response body')
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''

    for (const line of lines) {
      const trimmed = line.trim()
      if (!trimmed.startsWith('data: ')) continue
      const data = trimmed.slice(6)
      if (data === '[DONE]') return
      try {
        yield JSON.parse(data)
      } catch {
        // skip malformed events
      }
    }
  }
}

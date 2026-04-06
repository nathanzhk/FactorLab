// === Decision Tree ===

export interface ComparisonNode {
  id: string
  type: 'comparison'
  operator: '<' | '<=' | '>' | '>=' | '==' | '!='
  indicator_type: string
  output: string
  threshold: number
  params?: Record<string, number>
}

export interface LogicalNode {
  id: string
  type: 'logical'
  operator: 'AND' | 'OR'
  children: TreeNode[]
}

export type TreeNode = ComparisonNode | LogicalNode

export interface DecisionTree {
  root: TreeNode
}

// === Strategy ===

export interface StrategyConfig {
  symbol: string
  timeframe: string
  initial_capital: number
  buy_tree: DecisionTree
  buy_size_pct: number
  sell_tree: DecisionTree
  sell_size_pct: number
  stop_loss_pct: number
  take_profit_pct: number
  commission_rate: number
  slippage_rate: number
}

export interface Strategy {
  id: number
  user_text: string
  parsed_config: Record<string, unknown>
  created_at: string
}

// === Backtest ===

export interface BacktestRequest {
  strategy_id?: number
  config?: StrategyConfigDTO
  start_date: string
  end_date: string
  data_source: 'binance' | 'yfinance'
  interval: string
}

export interface StrategyConfigDTO {
  symbol: string
  timeframe: string
  initial_capital: number
  buy_tree: Record<string, unknown>
  buy_size_pct: number
  sell_tree: Record<string, unknown>
  sell_size_pct: number
  stop_loss_pct: number
  take_profit_pct: number
  commission_rate: number
  slippage_rate: number
}

export interface TradeRecord {
  entry_price: number
  exit_price: number
  entry_time: string
  exit_time: string
  quantity: number
  pnl: number
  pnl_pct: number
  exit_reason: 'signal' | 'stop_loss' | 'take_profit'
}

export interface BacktestResult {
  total_return: number
  annualized_return: number
  max_drawdown: number
  sharpe_ratio: number
  win_rate: number
  profit_factor: number
  total_trades: number
  trades: TradeRecord[]
  equity_curve: EquityPoint[]
}

export interface EquityPoint {
  time: string
  value: number
}

export interface BacktestRun {
  id: number
  strategy_id: number
  status: 'pending' | 'running' | 'completed' | 'failed'
  result: BacktestResult | null
  error_message: string | null
  created_at: string
}

// === Agent Chat ===

export interface ChatStartResponse {
  session_id: string
}

export interface SessionStateResponse {
  buy_tree: Record<string, unknown> | null
  sell_tree: Record<string, unknown> | null
  active_side: string
  message_count: number
}

// === SSE Events ===

export type SSEEventType =
  | 'thinking'
  | 'trade'
  | 'progress'
  | 'result'
  | 'suggestion'
  | 'error'
  | 'message'
  | 'strategy_update'
  | 'candles'

export interface SSEEvent {
  type: SSEEventType
  content: string
}

// === UI Messages ===

export type MessageRole = 'user' | 'assistant' | 'strategy_update' | 'error'

export interface ChatMessage {
  id: string
  role: MessageRole
  content: string
  timestamp: number
}

// === Chart ===

export interface CandlestickData {
  time: string
  open: number
  high: number
  low: number
  close: number
  volume?: number
}

export interface TradeMarker {
  time: string
  position: 'belowBar' | 'aboveBar'
  color: string
  shape: 'arrowUp' | 'arrowDown'
  text: string
  price: number
}

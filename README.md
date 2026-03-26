# QuantCopilot

**AI-Powered Quantitative Trading Strategy Backtesting Platform**

QuantCopilot is an AI-driven quantitative trading strategy backtesting platform. Users describe trading strategies in natural language, which are parsed by an LLM into structured, executable parameters. The system runs historical backtests against real market data and streams results in real time, then feeds outcomes back to the AI for evaluation and optimization suggestions.

The core innovation is the **closed-loop workflow**:

**Describe → Parse → Backtest → Evaluate → Optimize**

Users iterate on strategies through a conversational interface — no code required.

## Target Users

- Individual traders and quantitative finance enthusiasts
- Developers interested in algorithmic trading
- Anyone who wants to validate a trading idea quickly with zero coding

## Key Objectives

- Accept natural language strategy descriptions and convert them to structured JSON via LLM
- Execute backtests against historical cryptocurrency and stock market data
- Stream AI reasoning, trade executions, and portfolio changes to the frontend in real time via SSE
- Provide AI-generated performance evaluation and strategy optimization suggestions
- Support English and Chinese (i18n) for global accessibility

---

## System Architecture

The system follows a decoupled frontend-backend architecture. The frontend is a single-page application (SPA) communicating with a Python backend via REST APIs and Server-Sent Events (SSE) for real-time streaming.

### High-Level Data Flow

```
[User Input] → [LLM Parse + Stream] → [Strategy JSON] → [Backtest Engine + Stream] → [Results] → [LLM Evaluate + Stream] → [Suggestions]
```

1. User inputs a trading strategy in natural language (English or Chinese)
2. Backend forwards the text to an LLM, which streams its reasoning process and outputs a structured JSON strategy definition
3. User confirms the parsed strategy; backend fetches historical market data and starts the backtest engine
4. Backtest engine streams each trade event (buy/sell signals, portfolio updates, progress) to the frontend via SSE
5. Upon completion, the full backtest summary is sent to the LLM for performance evaluation
6. LLM streams back analysis and optimization suggestions; user can refine and re-run

---

## Key Modules

### LLM Strategy Parser (`llm_service.py`)

Converts natural language strategy descriptions into structured JSON using an OpenAI-compatible API with streaming. The output follows a predefined schema covering entry conditions, exit rules (take-profit / stop-loss), position sizing, and optional filters (e.g., trend filters, time-of-day restrictions).

Output validation is enforced via Pydantic models. If the LLM output fails validation, a retry mechanism with refined prompts is triggered. The entire reasoning process is streamed to the frontend so users can observe how the AI interprets their words.

### Backtest Engine (`backtest_engine.py`)

The core computation module. It loads historical OHLCV (Open, High, Low, Close, Volume) data, iterates through each time bar chronologically, evaluates strategy conditions using technical indicators, and simulates trades with realistic constraints (commission fees, slippage modeling).

The engine is implemented as an **async generator** — each trade event and periodic progress update is yielded as it occurs, enabling real-time SSE streaming rather than batch processing.

**Output metrics:** total return, annualized return, maximum drawdown, Sharpe ratio, win rate, profit factor, and per-trade breakdown.

### Data Provider Layer (`data_provider.py`)

An abstract data provider interface with pluggable implementations. The primary provider fetches cryptocurrency data from the Binance public API (free, no API key required). A secondary provider uses yfinance for US stock data. This abstraction allows future extension to additional markets.

The provider handles data caching (SQLite-backed) to avoid redundant API calls and includes data validation/cleaning logic for handling gaps and anomalies.

### AI Evaluator (`llm_evaluator.py`)

After a backtest completes, this module feeds the performance summary (key metrics, trade log, equity curve characteristics) back to the LLM. The AI analyzes strengths and weaknesses and proposes specific, actionable optimizations — such as adjusting indicator parameters, adding trend filters, or modifying risk management rules.

Suggestions are returned as both human-readable text (streamed to the chat UI) and optionally as a modified strategy JSON that users can one-click re-run.

### Real-Time Streaming Layer (SSE)

All three AI interactions (parse, backtest, evaluate) use Server-Sent Events for real-time frontend updates. FastAPI's `StreamingResponse` pushes events, each carrying a `type` field (`thinking`, `trade`, `progress`, `result`, `suggestion`) that the frontend dispatches to the appropriate UI component.

SSE was chosen over WebSocket because the data flow is unidirectional (server → client), simplifying implementation and avoiding connection state management.

### Frontend Dashboard

A single-page application with three primary zones:

- **Chat Panel (left):** Conversational interface for strategy input, AI reasoning display, and evaluation results. Supports streaming text rendering.
- **Chart Panel (center):** Interactive candlestick/line chart displaying price data with real-time buy/sell markers and an equity curve overlay. Trade annotations appear progressively as the backtest streams events.
- **Status Panel (right):** Real-time portfolio state including cash balance, current positions, unrealized P&L, trade count, and a progress bar during backtesting.

### Internationalization (i18n)

All UI text is externalized into locale JSON files (`en`, `zh`) using `react-i18next`. Language can be toggled at runtime. AI conversation content does not require translation — the LLM naturally responds in the user's input language.

---

## Technology Stack

### Backend

| Technology | Role | Rationale |
|---|---|---|
| Python 3.11+ | Runtime | Industry standard for quantitative finance and data processing |
| FastAPI | Web Framework | Native async support, auto-generated Swagger docs, Pydantic integration |
| Pydantic | Data Validation | Enforces strict typing for strategy schemas and API contracts |
| Pandas | Data Processing | De facto standard for time-series and tabular data manipulation |
| pandas-ta | Technical Indicators | Comprehensive indicator library (RSI, MACD, Bollinger Bands, etc.) |
| OpenAI SDK | LLM Integration | Streaming support, function calling, structured output |
| SQLite | Persistence | Lightweight, zero-config; stores strategy history and data cache |
| yfinance | US Stock Data | Free historical OHLCV data for US equities |
| httpx / aiohttp | Binance API Client | Async HTTP client for cryptocurrency data fetching |

### Frontend

| Technology | Role | Rationale |
|---|---|---|
| TypeScript | Language | Static typing reduces bugs and improves maintainability |
| React 18 | UI Framework | Component-based architecture, concurrent rendering |
| Vite | Build Tool | Fast HMR, lightweight; SPA does not need Next.js SSR/SSG |
| Zustand | State Management | Minimal API, ideal for managing streaming event state |
| TanStack Query | Data Fetching | Caching, retry, loading states for standard REST calls |
| shadcn/ui | Component Library | Composable, accessible, Tailwind-based UI primitives |
| Recharts / Lightweight Charts | Charting | Recharts for general charts; TradingView Lightweight Charts for candlestick/financial data |
| react-i18next | Internationalization | Mature i18n solution with runtime locale switching |
| Tailwind CSS | Styling | Utility-first CSS for rapid, consistent styling |

### Infrastructure

| Technology | Role | Rationale |
|---|---|---|
| Docker + docker-compose | Containerization | One-command local setup; demonstrates DevOps awareness |
| SSE (Server-Sent Events) | Real-time Communication | Unidirectional streaming; simpler than WebSocket for this use case |
| SQLite | Data Cache | Local caching of historical market data to reduce API calls |

---

## Why Vite + React Instead of Next.js

This is a tool-oriented single-page application. It does not require SEO (no public-facing content to index), server-side rendering, or complex multi-page routing. The entire user experience happens within a single dashboard view: input strategy → view charts → read AI feedback.

Vite keeps the frontend lightweight with faster build times and simpler deployment.

---

## Extension Points

### Pluggable Data Providers

The `DataProvider` abstract base class allows new market data sources to be added without modifying existing code. Future providers could include A-share markets (via AKShare/Tushare), forex, or commodities — each as a simple class implementing the same interface.

### Strategy DSL / Rule Engine

The structured JSON strategy schema can evolve into a lightweight DSL (Domain-Specific Language), allowing users to compose complex, multi-condition strategies with logical operators (AND/OR/NOT), nested conditions, and multi-timeframe analysis.

### LLM Provider Abstraction

The LLM integration layer can be abstracted to support multiple providers (OpenAI, Anthropic Claude, open-source models via Ollama), demonstrating dependency inversion and making the system resilient to API changes or cost optimization.

### Multi-Asset / Portfolio Backtesting

The current engine tests a single asset at a time. The architecture supports extension to multi-asset portfolio backtesting with correlation analysis, asset allocation, and rebalancing strategies.

### Live Paper Trading

Since the backtest engine already processes real-time data events, extending it to consume live WebSocket market feeds for paper trading (simulated real-time trading without real money) is architecturally straightforward.

---

## Project Structure

```
quant-copilot/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── routers/
│   │   │   ├── strategy.py          # /api/strategy/* endpoints
│   │   │   └── backtest.py          # /api/backtest/* endpoints
│   │   ├── services/
│   │   │   ├── llm_service.py       # LLM parsing + evaluation
│   │   │   ├── backtest_engine.py   # Core backtest logic
│   │   │   └── data_provider.py     # Market data abstraction
│   │   ├── models/                  # Pydantic schemas
│   │   └── core/                    # Config, constants
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/              # React components
│   │   ├── hooks/                   # Custom hooks (useBacktestStream, etc.)
│   │   ├── stores/                  # Zustand stores
│   │   ├── services/                # API call wrappers
│   │   ├── types/                   # TypeScript interfaces
│   │   └── locales/                 # i18n JSON files (en, zh)
│   └── package.json
├── docker-compose.yml
└── README.md
```

---

## Getting Started

```bash
# Clone the repository
git clone https://github.com/your-username/quant-copilot.git
cd quant-copilot

# Start with Docker
docker-compose up --build

# Or run separately:

# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

---

## License

MIT

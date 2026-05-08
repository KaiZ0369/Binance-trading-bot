# Binance Futures Trading Bot

A CLI-based trading bot for the Binance Futures Demo environment. Built with Python, it supports placing Market, Limit, and Stop-Limit orders on USDT-M pairs through `https://demo-fapi.binance.com`.

---

## Features

- Place **Market**, **Limit**, and **Stop-Limit** orders
- Check your **wallet balance** and unrealized PnL
- View all **open orders** (including pending stop orders)
- Rich terminal UI with colored tables and status messages
- Rotating log files for every API interaction
- Pre-flight input validation before hitting the API

---

## Project Structure

```
Binance/
├── bot/
│   ├── __init__.py
│   ├── account.py      # Balance queries and open order fetching
│   ├── client.py       # Binance API client wrapper
│   ├── logger.py       # Logging setup (console + file)
│   ├── orders.py       # Order placement logic
│   └── validators.py   # Input validation
├── logs/
│   └── trading_bot.log # Auto-generated log file
├── .env                # Your API credentials (not committed)
├── .env.example        # Template for .env
├── cli.py              # Main entry point
├── pyproject.toml      # Dependencies
└── README.md
```

---

## Setup

### 1. Prerequisites

- **Python 3.14+**
- **[uv](https://github.com/astral-sh/uv)** — used as the package manager

### 2. Clone and install dependencies

```bash
git clone <https://github.com/KaiZ0369/Binance-trading-bot.git>
cd Binance
uv sync
```

This will create a virtual environment and install everything from `pyproject.toml`.

### 3. Get your API keys

Go to the [Binance Futures Demo Trading](https://www.binance.com/en/futures/testnet) page, log in, and generate an API key.

### 4. Configure credentials

Copy the example env file and paste your keys:

```bash
cp .env.example .env
```

Then edit `.env`:

```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

### 5. Verify the connection

```bash
uv run cli.py --test-connection
```

You should see:

```
Success! Connection to Binance Demo API is working.
```

---

## Usage

### Check your balance

```bash
uv run cli.py --balance
```

Output:

```
    Binance Futures Account Balance
          (/fapi/v3/balance)
┌──────────────────────┬──────────────┐
│ Field                │        Value │
├──────────────────────┼──────────────┤
│ Total Wallet Balance │ 4772.63 USDT │
│ Cross Wallet Balance │ 4772.63 USDT │
│ Cross Unrealized PnL │    0.00 USDT │
│ Available Balance    │ 4772.63 USDT │
│ Max Withdraw Amount  │ 4772.63 USDT │
└──────────────────────┴──────────────┘
```

### Place a Market order

Buy 0.1 BTC at market price:

```bash
uv run cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1
```

Sell it back:

```bash
uv run cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.1
```

### Place a Limit order

Sell 0.01 BTC at a specific price:

```bash
uv run cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 100000
```

### Place a Stop-Limit order

Set a trigger (stop) price and an execution (limit) price:

```bash
uv run cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 --price 95000 --stop-price 94000
```

When BTCUSDT hits 94,000, a limit buy order at 95,000 is placed automatically.

### View open orders

```bash
uv run cli.py --open-orders
```

Filter by symbol:

```bash
uv run cli.py --open-orders --symbol BTCUSDT
```

---

## CLI Reference

| Flag | Short | Description |
|------|-------|-------------|
| `--symbol` | `-s` | Trading pair (e.g. `BTCUSDT`) |
| `--side` | `-d` | `BUY` or `SELL` |
| `--type` | `-t` | `MARKET`, `LIMIT`, or `STOP` |
| `--quantity` | `-q` | Amount to trade |
| `--price` | `-p` | Limit price (required for `LIMIT` and `STOP`) |
| `--stop-price` | `-sp` | Trigger price (required for `STOP`) |
| `--balance` | `-b` | Show wallet balance |
| `--open-orders` | `-o` | List open orders |
| `--test-connection` | — | Test API connectivity |

---

## Logs

All API requests and responses are logged to `logs/trading_bot.log`. Logs rotate automatically after 5MB (keeps up to 5 backups). You can change the log level in `.env`:

```
LOG_LEVEL=DEBUG
```

---

## Design Decisions

- **Demo only** — the bot is hardcoded to use the Binance Demo API to prevent accidental real trades.
- **USDT-M pairs** — assumes symbols like `BTCUSDT`, `ETHUSDT`, etc.
- **GTC for limit orders** — all limit and stop-limit orders use Good Till Cancelled.
- **Algorithmic order handling** — stop orders return a different response format from Binance (`algoId` instead of `orderId`). The bot normalizes both into a consistent output.

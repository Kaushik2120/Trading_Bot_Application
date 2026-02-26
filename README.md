# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**.

---

## Features

- ✅ Place **Market**, **Limit**, and **Stop-Market** orders
- ✅ Supports **BUY** and **SELL** sides
- ✅ Full input validation with helpful error messages
- ✅ Structured logging to file (`logs/`) and console
- ✅ Clean separation: client layer / order logic / CLI / validators
- ✅ API credentials via CLI flags or environment variables

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, requests)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logging setup
│   └── cli.py             # CLI entry point
├── logs/                  # Auto-created; log files written here
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet Credentials

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Log in (or register) and generate API keys from your account settings
3. Note your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Credentials

**Option A — Environment variables (recommended):**

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

**Option B — CLI flags:**

```bash
python -m bot.cli --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

---

## How to Run

Run all commands from inside the `trading_bot/` directory:

```bash
cd trading_bot
```

### Market BUY

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit SELL

```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

### Stop-Market SELL (Bonus)

```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 48000
```

### Help

```bash
python -m bot.cli --help
```

---

## Example Output

```
╔══════════════════════════════════════════╗
║   Binance Futures Testnet Trading Bot    ║
╚══════════════════════════════════════════╝

📄  Logging to: logs/trading_bot_20250226.log

📋  Order Request Summary
──────────────────────────────────────────
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Quantity     : 0.01
──────────────────────────────────────────

✅  Order placed successfully!
──────────────────────────────────────────
  Order ID     : 3951409093
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 67432.10
──────────────────────────────────────────
```

---

## Logging

Log files are written to `logs/trading_bot_YYYYMMDD.log`. Each file contains:

- All API requests (method, endpoint, parameters)
- All API responses (status, full body)
- Order request summaries and response details
- Errors and exceptions with context

---

## Assumptions

- Only **USDT-M** Futures Testnet is targeted (`https://testnet.binancefuture.com`)
- `timeInForce` defaults to `GTC` for LIMIT orders
- Quantity and price precision must comply with Binance symbol rules (check via `/fapi/v1/exchangeInfo` if you hit filter errors)
- No `python-binance` library is used — all API calls are direct REST via `requests`

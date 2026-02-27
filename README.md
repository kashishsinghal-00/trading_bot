# Trading Bot – Binance USDT-M Futures Testnet

This project is a small, production-quality Python 3.x trading bot that places BUY and SELL MARKET and LIMIT orders on **Binance USDT-M Futures Testnet**.

It uses:

- `python-binance` for Binance API access
- `python-dotenv` for environment variable management
- A clean, modular architecture with separate modules for client, validation, orders, logging, and CLI

> **Important**: This bot is configured for **testnet only** (no real funds). The underlying testnet base URL is `https://testnet.binancefuture.com`.

---

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  requirements.txt
  README.md
```

---

## Setup

### 1. Create and activate a virtual environment (recommended)

```bash
cd trading_bot

python -m venv .venv

# On Linux / macOS
source .venv/bin/activate

# On Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

From inside the `trading_bot` directory with the virtual environment activated:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Configure API Keys

The bot reads the following environment variables:

- `BINANCE_API_KEY`
- `BINANCE_SECRET_KEY`

You can set them either by **exporting** them in your shell or by using a **`.env` file**.

### Option A: Export in your shell

#### Linux / macOS (bash/zsh)

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_SECRET_KEY="your_testnet_secret_key"
```

#### Windows (PowerShell – session only)

```powershell
$env:BINANCE_API_KEY = "your_testnet_api_key"
$env:BINANCE_SECRET_KEY = "your_testnet_secret_key"
```

#### Windows (Command Prompt – session only)

```cmd
set BINANCE_API_KEY=your_testnet_api_key
set BINANCE_SECRET_KEY=your_testnet_secret_key
```

### Option B: Use a `.env` file

Create a file named `.env` in the project root (`trading_bot/`) with:

```text
BINANCE_API_KEY=your_testnet_api_key
BINANCE_SECRET_KEY=your_testnet_secret_key
```

The bot uses `python-dotenv` to load this file automatically.

---

## Usage

All commands are run from the **project root** (the directory containing `cli.py`).

### General CLI Format

```bash
python -m trading_bot.cli \
  --symbol SYMBOL \
  --side BUY|SELL \
  --type MARKET|LIMIT \
  --quantity FLOAT \
  [--price FLOAT]        # required for LIMIT
```

### Example: MARKET Order

BUY 0.001 BTCUSDT as a MARKET order:

```bash
python -m trading_bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Example: LIMIT Order

SELL 0.001 BTCUSDT as a LIMIT order at 60,000 USDT:

```bash
python -m trading_bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 60000
```

The bot will:

1. Validate all inputs (symbol, side, type, quantity, price).
2. Create an order on **Binance USDT-M Futures Testnet**.
3. Print:
   - A clear **order request summary**.
   - A formatted **order response** (including `orderId`, `status`, `executedQty`, and `avgPrice` if available).
   - A clear **success/failure message**.

---

## Logging

Logging is configured via `bot/logging_config.py` and:

- Writes to `bot.log` in the project root.
- Uses log level **INFO** by default.
- Formats entries with timestamp, level, logger name, and message.
- Logs:
  - **INFO** entries for outgoing order requests and successful responses.
  - **ERROR** entries for validation errors, API errors, and network errors.

### Sample `bot.log` Output

Below are example excerpts from `bot.log` for **one MARKET** and **one LIMIT** order.  
Note: Timestamps, IDs, and prices are illustrative.

#### Example: MARKET Order (BUY)

```text
2026-02-27 06:00:01,123 - INFO - bot.client - ORDER_REQUEST symbol=BTCUSDT side=BUY type=MARKET quantity=0.001 price=N/A
2026-02-27 06:00:01,456 - INFO - bot.orders - Placing MARKET order: symbol=BTCUSDT side=BUY quantity=0.001
2026-02-27 06:00:02,001 - INFO - bot.client - ORDER_RESPONSE symbol=BTCUSDT side=BUY type=MARKET status=FILLED orderId=123456 executedQty=0.001 avgPrice=60050.0
```

#### Example: LIMIT Order (SELL)

```text
2026-02-27 06:05:10,789 - INFO - bot.client - ORDER_REQUEST symbol=BTCUSDT side=SELL type=LIMIT quantity=0.001 price=61000.0
2026-02-27 06:05:10,990 - INFO - bot.orders - Placing LIMIT order: symbol=BTCUSDT side=SELL quantity=0.001 price=61000.0 tif=GTC
2026-02-27 06:05:11,432 - INFO - bot.client - ORDER_RESPONSE symbol=BTCUSDT side=SELL type=LIMIT status=NEW orderId=123789 executedQty=0.000 avgPrice=N/A
```

On failures, you will see corresponding `ERROR` entries with stack traces stored in `bot.log`.

---

## Notes

- This bot uses **USDT-M Futures testnet** only and will not execute real trades on the live exchange.
- Input validation ensures:
  - `side` ∈ {`BUY`, `SELL`}
  - `type` ∈ {`MARKET`, `LIMIT`}
  - `quantity` > 0
  - `price` is provided and > 0 for LIMIT orders
  - `symbol` is a non-empty, uppercase, alphanumeric string ending with `USDT`
- All errors (invalid input, missing configuration, API failures, network problems) are surfaced clearly on the CLI and logged to `bot.log`.


# Trading Bot - Binance Futures Testnet

Simple CLI based trading bot that places MARKET and LIMIT orders on Binance
Futures Testnet (USDT-M).

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py          Binance REST client (signing, requests, error handling)
    orders.py           order request building + placing + printing output
    validators.py        input validation
    logging_config.py    log file setup
    cli.py                CLI entry point
  logs/
    market_order_sample.log
    limit_order_sample.log
  requirements.txt
  .env.example
  README.md
```

## Setup

1. Create a Binance Futures Testnet account: https://testnet.binancefuture.com
2. Generate API key + secret from the testnet dashboard.
3. Clone this repo and create a virtual environment

```
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and fill in your testnet API key/secret

```
cp .env.example .env
```

## Running

Place a MARKET order:

```
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Place a LIMIT order:

```
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

Every run prints an order request summary, the raw response from Binance
(orderId, status, executedQty, avgPrice) and a success/failure message. All
requests, responses and errors also get written to `logs/trading_bot.log`.

## Assumptions

- Only USDT-M futures are supported, since that's what the task asks for.
- `timeInForce` for LIMIT orders defaults to GTC, it's not exposed as a CLI
  flag right now since the task didn't ask for it.
- Quantity/price precision (step size, tick size) is whatever Binance testnet
  accepts for the symbol - the bot doesn't round it, so use sensible values
  for the symbol you're testing with.
- Recommended to test with a small quantity (e.g. 0.001 - 0.01 BTCUSDT) since
  it's a shared testnet.

## Notes

`logs/market_order_sample.log` and `logs/limit_order_sample.log` are actual
log output from one MARKET and one LIMIT order placed on the testnet while
building this.

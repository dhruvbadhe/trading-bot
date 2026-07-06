import os
import sys
import argparse

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import setup_logging

BASE_URL = "https://testnet.binancefuture.com"


def parse_args():
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Simplified trading bot for Binance Futures Testnet (USDT-M)",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, default=None, help="Required for LIMIT orders")

    return parser.parse_args()


def main():
    load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("BINANCE_API_KEY and BINANCE_API_SECRET must be set (see .env.example)")
        sys.exit(1)

    logger = setup_logging(os.path.join("logs", "trading_bot.log"))

    args = parse_args()

    client = BinanceFuturesClient(api_key, api_secret, BASE_URL)
    order_manager = OrderManager(client)

    try:
        order_manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"Invalid input: {exc}")
        sys.exit(1)
    except ConnectionError as exc:
        print(f"Network problem: {exc}")
        sys.exit(1)
    except Exception as exc:
        print(f"Something went wrong: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

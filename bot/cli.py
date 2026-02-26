"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
  python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 48000
"""

import argparse
import os
import sys

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logging
from .orders import place_order
from .validators import ValidationError


BANNER = """
╔══════════════════════════════════════════╗
║   Binance Futures Testnet Trading Bot    ║
╚══════════════════════════════════════════╝
"""


def _print_result(result: dict):
    print("\n✅  Order placed successfully!")
    print("─" * 42)
    print(f"  Order ID     : {result['orderId']}")
    print(f"  Symbol       : {result['symbol']}")
    print(f"  Side         : {result['side']}")
    print(f"  Type         : {result['type']}")
    print(f"  Status       : {result['status']}")
    print(f"  Orig Qty     : {result['origQty']}")
    print(f"  Executed Qty : {result['executedQty']}")
    if result.get("avgPrice") and float(result["avgPrice"]) > 0:
        print(f"  Avg Price    : {result['avgPrice']}")
    if result.get("price") and float(result["price"]) > 0:
        print(f"  Limit Price  : {result['price']}")
    if result.get("stopPrice") and float(result["stopPrice"]) > 0:
        print(f"  Stop Price   : {result['stopPrice']}")
    print("─" * 42)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit SELL:
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000

  Stop-Market SELL:
    python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 48000
        """,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Quantity to buy/sell")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument(
        "--stop-price", dest="stop_price", default=None, help="Stop price (required for STOP_MARKET)"
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("BINANCE_API_KEY"),
        help="Binance API key (or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.environ.get("BINANCE_API_SECRET"),
        help="Binance API secret (or set BINANCE_API_SECRET env var)",
    )
    return parser


def main():
    print(BANNER)

    parser = build_parser()
    args = parser.parse_args()

    log_file = setup_logging()
    print(f"📄  Logging to: {log_file}\n")

    # Validate credentials
    if not args.api_key or not args.api_secret:
        print(
            "❌  API credentials missing.\n"
            "    Set --api-key / --api-secret or export BINANCE_API_KEY / BINANCE_API_SECRET."
        )
        sys.exit(1)

    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    # Print request summary before placing
    print("📋  Order Request Summary")
    print("─" * 42)
    print(f"  Symbol       : {args.symbol.upper()}")
    print(f"  Side         : {args.side.upper()}")
    print(f"  Type         : {args.order_type.upper()}")
    print(f"  Quantity     : {args.quantity}")
    if args.price:
        print(f"  Price        : {args.price}")
    if args.stop_price:
        print(f"  Stop Price   : {args.stop_price}")
    print("─" * 42)
    print()

    try:
        result = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        _print_result(result)

    except ValidationError as exc:
        print(f"\n❌  Validation error: {exc}")
        sys.exit(2)

    except BinanceAPIError as exc:
        print(f"\n❌  Binance API error [{exc.code}]: {exc.message}")
        sys.exit(3)

    except (ConnectionError, TimeoutError) as exc:
        print(f"\n❌  Network error: {exc}")
        sys.exit(4)

    except Exception as exc:
        print(f"\n❌  Unexpected error: {exc}")
        sys.exit(99)


if __name__ == "__main__":
    main()

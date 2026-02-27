import argparse
import logging
import sys
from typing import Any, Dict

from .bot import (
    BinanceClient,
    ApiError,
    NetworkError,
    ConfigurationError,
    ValidationError,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price_if_required,
    validate_symbol,
    place_market_order,
    place_limit_order,
    setup_logging,
)


logger = logging.getLogger(__name__)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simple Binance USDT-M Futures testnet trading bot.",
    )
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol, e.g., BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity (float > 0)",
    )
    parser.add_argument(
        "--price",
        type=float,
        help="Order price (required for LIMIT orders)",
    )

    return parser.parse_args()


def _print_order_request_summary(request_summary: Dict[str, Any]) -> None:
    print("\n=== Order Request ===")
    print(f"Symbol : {request_summary.get('symbol')}")
    print(f"Side   : {request_summary.get('side')}")
    print(f"Type   : {request_summary.get('type')}")
    print(f"Qty    : {request_summary.get('quantity')}")
    price = request_summary.get("price")
    print(f"Price  : {price if price is not None else 'N/A'}")


def _print_order_response(response_summary: Dict[str, Any]) -> None:
    print("\n=== Order Response ===")
    print(f"Order ID     : {response_summary.get('orderId')}")
    print(f"Status       : {response_summary.get('status')}")
    print(f"Executed Qty : {response_summary.get('executedQty')}")
    print(f"Avg Price    : {response_summary.get('avgPrice') or 'N/A'}")


def main() -> None:
    setup_logging()

    args = _parse_args()

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price_if_required(order_type, args.price)
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"ERROR: Invalid input - {exc}")
        sys.exit(1)

    try:
        client = BinanceClient()
    except ConfigurationError as exc:
        logger.error("Configuration error: %s", exc)
        print(f"ERROR: {exc}")
        sys.exit(1)

    try:
        if order_type == "MARKET":
            request_summary, response_summary = place_market_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        else:
            # LIMIT
            request_summary, response_summary = place_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,  # type: ignore[arg-type]
            )
    except ApiError as exc:
        logger.error("Order failed due to Binance API error: %s", exc)
        print("\nOrder failed due to Binance API error.")
        print(f"Details: {exc}")
        sys.exit(1)
    except NetworkError as exc:
        logger.error("Order failed due to network error: %s", exc)
        print("\nOrder failed due to network error.")
        print(f"Details: {exc}")
        sys.exit(1)
    except Exception as exc:  # Defensive catch-all
        logger.error("Unexpected error while placing order: %s", exc, exc_info=True)
        print("\nOrder failed due to an unexpected error.")
        print(f"Details: {exc}")
        sys.exit(1)

    # Print user-facing summaries
    _print_order_request_summary(request_summary)
    _print_order_response(response_summary)

    print("\nOrder placed successfully.")
    print(f"Final status: {response_summary.get('status')}")


if __name__ == "__main__":
    main()


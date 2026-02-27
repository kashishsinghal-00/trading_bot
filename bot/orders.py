from typing import Any, Dict, Tuple, Optional
import logging

from .client import BinanceClient


logger = logging.getLogger(__name__)


def _build_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> Dict[str, Any]:
    return {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
    }


def _format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize key fields from the Binance Futures order response.
    """
    return {
        "symbol": response.get("symbol"),
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "side": response.get("side"),
        "type": response.get("type"),
        "price": response.get("price"),
        "origQty": response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice") or None,
        "updateTime": response.get("updateTime") or response.get("transactTime"),
    }


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Place a MARKET order and return (request_summary, response_summary).
    """
    order_type = "MARKET"
    request_summary = _build_request_summary(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=None,
    )

    logger.info(
        "Placing MARKET order: symbol=%s side=%s quantity=%s",
        symbol,
        side,
        quantity,
    )

    raw_response = client.create_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
    )
    response_summary = _format_order_response(raw_response)

    return request_summary, response_summary


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Place a LIMIT order and return (request_summary, response_summary).
    """
    order_type = "LIMIT"
    request_summary = _build_request_summary(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    logger.info(
        "Placing LIMIT order: symbol=%s side=%s quantity=%s price=%s tif=%s",
        symbol,
        side,
        quantity,
        price,
        time_in_force,
    )

    raw_response = client.create_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
    )
    response_summary = _format_order_response(raw_response)

    return request_summary, response_summary


import logging
import os
from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv
import requests


logger = logging.getLogger(__name__)


class BinanceClientError(Exception):
    """Base error type for Binance client failures."""


class ConfigurationError(BinanceClientError):
    """Raised when required configuration (e.g., API keys) is missing or invalid."""


class ApiError(BinanceClientError):
    """Raised when Binance returns an API-level error (4xx/5xx with JSON payload)."""


class NetworkError(BinanceClientError):
    """Raised when a network or connectivity issue occurs."""


class BinanceClient:
    """
    Thin wrapper around python-binance's `Client` for USDT-M Futures testnet.

    - Uses environment variables BINANCE_API_KEY and BINANCE_SECRET_KEY.
    - Connects to Binance Futures USDT-M testnet (https://testnet.binancefuture.com).
    - Exposes a single high-level `create_order` method.
    """

    def __init__(self) -> None:
        load_dotenv()

        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_SECRET_KEY")

        if not api_key or not api_secret:
            raise ConfigurationError(
                "Missing API credentials. Please set BINANCE_API_KEY and "
                "BINANCE_SECRET_KEY environment variables."
            )

        # testnet=True ensures we talk to Binance testnet environments.
        self._client = Client(api_key=api_key, api_secret=api_secret, testnet=True)

        # NOTE: python-binance routes futures calls to the appropriate futures URL.
        # For USDT-M Futures testnet this resolves to https://testnet.binancefuture.com.

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Create a USDT-M futures order on Binance testnet.

        Parameters:
            symbol: Trading pair symbol, e.g., BTCUSDT.
            side: BUY or SELL.
            order_type: MARKET or LIMIT.
            quantity: Order quantity.
            price: Required for LIMIT orders.
            time_in_force: Time-in-force policy (e.g., GTC). Used for LIMIT.

        Returns:
            Raw response dictionary from Binance Futures API.

        Raises:
            ApiError: When Binance returns an API error response.
            NetworkError: When a network or connectivity error occurs.
        """
        order_params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            order_params["price"] = price
            order_params["timeInForce"] = time_in_force

        logger.info(
            "ORDER_REQUEST symbol=%s side=%s type=%s quantity=%s price=%s",
            symbol,
            side,
            order_type,
            quantity,
            price if price is not None else "N/A",
        )

        try:
            response = self._client.futures_create_order(**order_params)
        except BinanceAPIException as exc:
            logger.error(
                "Binance API error (code=%s, status=%s): %s",
                getattr(exc, "code", "unknown"),
                getattr(exc, "status_code", "unknown"),
                getattr(exc, "message", str(exc)),
                exc_info=True,
            )
            raise ApiError(
                f"Binance API error (code={getattr(exc, 'code', 'unknown')}): "
                f"{getattr(exc, 'message', str(exc))}"
            ) from exc
        except (BinanceRequestException, requests.RequestException) as exc:
            logger.error("Network error while calling Binance API: %s", exc, exc_info=True)
            raise NetworkError("Network error while communicating with Binance.") from exc
        except Exception as exc:  # Defensive catch-all for unexpected failures.
            logger.error("Unexpected error while creating order: %s", exc, exc_info=True)
            raise BinanceClientError("Unexpected error while creating order.") from exc

        logger.info(
            "ORDER_RESPONSE symbol=%s side=%s type=%s status=%s orderId=%s executedQty=%s avgPrice=%s",
            response.get("symbol"),
            response.get("side"),
            response.get("type"),
            response.get("status"),
            response.get("orderId"),
            response.get("executedQty"),
            response.get("avgPrice") or "N/A",
        )

        return response


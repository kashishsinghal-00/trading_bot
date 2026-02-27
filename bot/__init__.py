"""
Core trading bot package.

This package provides:

- `BinanceClient` for interacting with Binance USDT-M Futures testnet.
- Order helper functions for placing market and limit orders.
- Validation utilities for CLI input.
- Centralized logging configuration.
"""

from .client import BinanceClient, ApiError, NetworkError, ConfigurationError  # noqa: F401
from .orders import place_market_order, place_limit_order  # noqa: F401
from .validators import (  # noqa: F401
    ValidationError,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price_if_required,
    validate_symbol,
)
from .logging_config import setup_logging  # noqa: F401


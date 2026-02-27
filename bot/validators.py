from typing import Optional


class ValidationError(ValueError):
    """Raised when CLI input fails validation."""


def validate_side(side: str) -> str:
    """
    Validate and normalize order side.

    Accepts BUY or SELL (case-insensitive).
    """
    if side is None:
        raise ValidationError("Side is required.")

    normalized = side.strip().upper()
    if normalized not in {"BUY", "SELL"}:
        raise ValidationError("Side must be either BUY or SELL.")

    return normalized


def validate_order_type(order_type: str) -> str:
    """
    Validate and normalize order type.

    Accepts MARKET or LIMIT (case-insensitive).
    """
    if order_type is None:
        raise ValidationError("Order type is required.")

    normalized = order_type.strip().upper()
    if normalized not in {"MARKET", "LIMIT"}:
        raise ValidationError("Order type must be either MARKET or LIMIT.")

    return normalized


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Quantity must be convertible to float and strictly greater than zero.
    """
    try:
        value = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError("Quantity must be a numeric value.")

    if value <= 0:
        raise ValidationError("Quantity must be greater than 0.")

    return value


def validate_price_if_required(order_type: str, price: Optional[float]) -> Optional[float]:
    """
    Validate price when required.

    - For LIMIT orders, price is required and must be > 0.
    - For MARKET orders, price must not be provided (ignored if given).
    """
    normalized_type = validate_order_type(order_type)

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            value = float(price)
        except (TypeError, ValueError):
            raise ValidationError("Price must be a numeric value.")

        if value <= 0:
            raise ValidationError("Price must be greater than 0.")

        return value

    # MARKET order: price should not be required; ignore if passed.
    if price is not None:
        # Do a light sanity check so obviously invalid data is rejected early.
        try:
            float(price)
        except (TypeError, ValueError):
            raise ValidationError("Price, if provided, must be numeric.")

    return None


def validate_symbol(symbol: str) -> str:
    """
    Basic validation for trading symbol format.

    - Must be non-empty string.
    - Must be alphanumeric.
    - Must be uppercase.
    - For USDT-margined futures, typically ends with 'USDT'.
    """
    if symbol is None:
        raise ValidationError("Symbol is required.")

    cleaned = symbol.strip().upper()
    if not cleaned:
        raise ValidationError("Symbol cannot be empty.")

    if not cleaned.isalnum():
        raise ValidationError("Symbol must be alphanumeric (e.g., BTCUSDT).")

    if not cleaned.endswith("USDT"):
        raise ValidationError("Symbol should be a USDT-margined pair (e.g., BTCUSDT).")

    return cleaned


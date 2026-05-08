from typing import Optional
from bot.logger import logger

def validate_side(side: str) -> str:
    """Validates the order side."""
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValueError(f"Invalid side: {side}. Must be BUY or SELL.")
    return side

def validate_type(order_type: str) -> str:
    """Validates the order type."""
    order_type = order_type.upper()
    valid_types = ["MARKET", "LIMIT", "STOP"]
    if order_type not in valid_types:
        raise ValueError(f"Invalid order type: {order_type}. Must be one of {valid_types}.")
    return order_type

def validate_quantity(quantity: float) -> float:
    """Validates the order quantity."""
    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0. Got: {quantity}")
    return float(quantity)

def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validates the order price for LIMIT and STOP orders."""
    if order_type in ["LIMIT", "STOP"]:
        if price is None:
            raise ValueError(f"Price is required for {order_type} orders.")
        if price <= 0:
            raise ValueError(f"Price must be greater than 0. Got: {price}")
        return float(price)
    return None

def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """Validates the stop price for STOP orders."""
    if order_type == "STOP":
        if stop_price is None:
            raise ValueError("Stop Price is required for STOP orders.")
        if stop_price <= 0:
            raise ValueError(f"Stop Price must be greater than 0. Got: {stop_price}")
        return float(stop_price)
    return None

def validate_symbol(symbol: str) -> str:
    """Validates the symbol format."""
    symbol = symbol.upper()
    if not symbol.endswith("USDT"):
        logger.warning(f"Symbol {symbol} does not end with USDT. Futures Testnet usually uses USDT-M.")
    return symbol

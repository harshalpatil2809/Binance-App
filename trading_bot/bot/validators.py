"""Input validators for trading bot."""

import logging
from typing import Tuple


logger = logging.getLogger("trading_bot")


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
    
    Returns:
        Validated symbol in uppercase
    
    Raises:
        ValidationError: If symbol format is invalid
    """
    symbol = symbol.upper().strip()
    
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    if len(symbol) < 4:
        raise ValidationError("Symbol must be at least 4 characters (e.g., BTCUSDT)")
    
    if not symbol.endswith("USDT"):
        raise ValidationError("Only USDT trading pairs are supported")
    
    if not all(c.isalpha() or c.isdigit() for c in symbol):
        raise ValidationError("Symbol can only contain alphanumeric characters")
    
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side (BUY or SELL).
    
    Args:
        side: Order side
    
    Returns:
        Validated side in uppercase
    
    Raises:
        ValidationError: If side is invalid
    """
    side = side.upper().strip()
    
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid side '{side}'. Must be BUY or SELL")
    
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.
    
    Args:
        order_type: Order type (MARKET or LIMIT)
    
    Returns:
        Validated order type in uppercase
    
    Raises:
        ValidationError: If order type is invalid
    """
    order_type = order_type.upper().strip()
    
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValidationError(f"Invalid order type '{order_type}'. Must be MARKET or LIMIT")
    
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
    
    Returns:
        Validated quantity as float
    
    Raises:
        ValidationError: If quantity is invalid
    """
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a number")
    
    if qty <= 0:
        raise ValidationError("Quantity must be greater than 0")
    
    logger.debug(f"Quantity validated: {qty}")
    return qty


def validate_price(price: str) -> float:
    """
    Validate order price.
    
    Args:
        price: Order price as string
    
    Returns:
        Validated price as float
    
    Raises:
        ValidationError: If price is invalid
    """
    try:
        p = float(price)
    except ValueError:
        raise ValidationError(f"Invalid price '{price}'. Must be a number")
    
    if p <= 0:
        raise ValidationError("Price must be greater than 0")
    
    logger.debug(f"Price validated: {p}")
    return p


def validate_leverage(leverage: str) -> int:
    """
    Validate leverage value.
    
    Args:
        leverage: Leverage value as string
    
    Returns:
        Validated leverage as integer
    
    Raises:
        ValidationError: If leverage is invalid
    """
    try:
        lev = int(leverage)
    except ValueError:
        raise ValidationError(f"Invalid leverage '{leverage}'. Must be an integer")
    
    if lev < 1 or lev > 125:
        raise ValidationError("Leverage must be between 1 and 125")
    
    logger.debug(f"Leverage validated: {lev}")
    return lev


def validate_all_order_params(
    symbol: str, 
    side: str, 
    order_type: str, 
    quantity: str,
    price: str = None,
    leverage: str = "1"
) -> Tuple[str, str, str, float, float, int]:
    """
    Validate all order parameters at once.
    
    Args:
        symbol: Trading symbol
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Order price (required for LIMIT orders)
        leverage: Order leverage (default: 1)
    
    Returns:
        Tuple of validated parameters
    
    Raises:
        ValidationError: If any parameter is invalid
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_leverage = validate_leverage(leverage)
    
    if validated_order_type == "LIMIT":
        if not price:
            raise ValidationError("Price is required for LIMIT orders")
        validated_price = validate_price(price)
    else:
        validated_price = 0.0
    
    logger.info(f"All order parameters validated: {validated_symbol} {validated_side} {validated_order_type}")
    return validated_symbol, validated_side, validated_order_type, validated_quantity, validated_price, validated_leverage

"""
High-level order placement logic.
Wraps BinanceClient and returns structured result dicts.
"""

import logging
from decimal import Decimal
from typing import Any, Dict, Optional

from .client import BinanceClient, BinanceAPIError
from .validators import (
    ValidationError,
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)

logger = logging.getLogger(__name__)


def _format_order_result(response: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "orderId": response.get("orderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "origQty": response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
        "price": response.get("price"),
        "stopPrice": response.get("stopPrice"),
        "timeInForce": response.get("timeInForce"),
        "updateTime": response.get("updateTime"),
    }


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Validate inputs, log the request summary, place the order, and return
    a structured result. Raises ValidationError or BinanceAPIError on failure.
    """

    # --- Validate ---
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    qty = validate_quantity(quantity)

    parsed_price: Optional[Decimal] = None
    parsed_stop: Optional[Decimal] = None

    if order_type == "LIMIT":
        if not price:
            raise ValidationError("--price is required for LIMIT orders.")
        parsed_price = validate_price(price)

    if order_type == "STOP_MARKET":
        if not stop_price:
            raise ValidationError("--stop-price is required for STOP_MARKET orders.")
        parsed_stop = validate_price(stop_price)

    # --- Log request summary ---
    logger.info(
        "ORDER REQUEST | symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, qty, parsed_price, parsed_stop,
    )

    # --- Place order ---
    response = client.new_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=qty,
        price=parsed_price,
        stop_price=parsed_stop,
    )

    result = _format_order_result(response)
    logger.info("ORDER RESPONSE | %s", result)
    return result

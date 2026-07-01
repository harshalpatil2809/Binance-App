"""Order management and placement logic."""

import logging
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from bot.client import BinanceClient, BinanceClientError
from bot.validators import ValidationError


logger = logging.getLogger("trading_bot")


@dataclass
class Order:
    """Data class representing a trading order."""
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    leverage: int = 1
    timestamp: str = None
    order_id: Optional[int] = None
    status: str = "PENDING"
    
    def __post_init__(self):
        """Set timestamp if not provided."""
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert order to dictionary."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert order to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class OrderManager:
    """
    Manages order creation and placement.
    
    Provides a high-level interface for placing and managing orders.
    """
    
    def __init__(self, client: BinanceClient):
        """
        Initialize order manager.
        
        Args:
            client: BinanceClient instance
        """
        self.client = client
        self.orders: Dict[int, Order] = {}
        logger.info("OrderManager initialized")
    
    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        leverage: int = 1
    ) -> Order:
        """
        Create an order object (not placed yet).
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT)
            quantity: Order quantity
            price: Price (required for LIMIT orders)
            leverage: Leverage level
        
        Returns:
            Order object
        """
        order = Order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            leverage=leverage
        )
        logger.debug(f"Order created: {order}")
        return order
    
    def place_order(self, order: Order) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.
        
        Args:
            order: Order object to place
        
        Returns:
            API response dictionary
        
        Raises:
            BinanceClientError: If order placement fails
            ValidationError: If order parameters are invalid
        """
        try:
            logger.info(f"Placing order: {order.side} {order.quantity} {order.symbol} @ {order.price}")
            
            response = self.client.place_order(
                symbol=order.symbol,
                side=order.side,
                order_type=order.order_type,
                quantity=order.quantity,
                price=order.price,
                leverage=order.leverage
            )
            
            # Update order with response data
            order.order_id = response.get("orderId")
            order.status = response.get("status", "PLACED")
            
            # Store order
            if order.order_id:
                self.orders[order.order_id] = order
            
            logger.info(
                f"Order placed successfully - ID: {order.order_id}, "
                f"Status: {order.status}"
            )
            
            return response
        
        except BinanceClientError as e:
            order.status = "FAILED"
            logger.error(f"Order placement failed: {str(e)}")
            raise
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        leverage: int = 1
    ) -> Dict[str, Any]:
        """
        Place a market order (convenience method).
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            leverage: Leverage level
        
        Returns:
            API response dictionary
        
        Raises:
            BinanceClientError: If order placement fails
        """
        order = self.create_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity,
            leverage=leverage
        )
        return self.place_order(order)
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        leverage: int = 1
    ) -> Dict[str, Any]:
        """
        Place a limit order (convenience method).
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Order price
            leverage: Leverage level
        
        Returns:
            API response dictionary
        
        Raises:
            BinanceClientError: If order placement fails
        """
        order = self.create_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
            leverage=leverage
        )
        return self.place_order(order)
    
    def get_order_status(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        """
        Get the status of an order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Order status dictionary or None if not found
        """
        try:
            status = self.client.get_order_status(symbol, order_id)
            logger.info(f"Order status retrieved: {order_id} - {status.get('status')}")
            return status
        except BinanceClientError as e:
            logger.error(f"Failed to get order status: {str(e)}")
            return None
    
    def cancel_order(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        """
        Cancel an order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response or None if failed
        """
        try:
            response = self.client.cancel_order(symbol, order_id)
            logger.info(f"Order cancelled successfully: {order_id}")
            
            # Update order status if tracked
            if order_id in self.orders:
                self.orders[order_id].status = "CANCELLED"
            
            return response
        except BinanceClientError as e:
            logger.error(f"Failed to cancel order: {str(e)}")
            return None
    
    def get_order(self, order_id: int) -> Optional[Order]:
        """
        Get a tracked order by ID.
        
        Args:
            order_id: Order ID
        
        Returns:
            Order object or None if not found
        """
        return self.orders.get(order_id)
    
    def get_all_orders(self) -> Dict[int, Order]:
        """
        Get all tracked orders.
        
        Returns:
            Dictionary of all orders
        """
        return self.orders.copy()
    
    def format_order_output(self, order: Order, api_response: Optional[Dict] = None) -> str:
        """
        Format order information for display.
        
        Args:
            order: Order object
            api_response: Optional API response dictionary
        
        Returns:
            Formatted order information string
        """
        lines = [
            "=" * 60,
            "ORDER PLACED SUCCESSFULLY",
            "=" * 60,
            f"Symbol:        {order.symbol}",
            f"Side:          {order.side}",
            f"Type:          {order.order_type}",
            f"Quantity:      {order.quantity}",
        ]
        
        if order.price:
            lines.append(f"Price:         {order.price}")
        
        lines.extend([
            f"Leverage:      {order.leverage}x",
            f"Order ID:      {order.order_id}",
            f"Status:        {order.status}",
            f"Timestamp:     {order.timestamp}",
        ])
        
        if api_response:
            lines.append("")
            lines.append("API Response:")
            lines.append("-" * 60)
            for key, value in api_response.items():
                if key not in ["orderId", "status"]:
                    lines.append(f"  {key}: {value}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)

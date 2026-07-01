"""Binance Futures client wrapper."""

import logging
import os
from typing import Dict, Optional, Any
import requests
import hmac
import hashlib
import time
from urllib.parse import urlencode


logger = logging.getLogger("trading_bot")


class BinanceClientError(Exception):
    """Custom exception for Binance client errors."""
    pass


class BinanceClient:
    """
    Binance Futures Testnet API client.
    
    This client wraps the Binance Futures API for placing orders on testnet.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        testnet: bool = True
    ):
        """
        Initialize Binance client.
        
        Args:
            api_key: Binance API key (from environment or parameter)
            api_secret: Binance API secret (from environment or parameter)
            testnet: Use testnet if True, mainnet if False
        
        Raises:
            BinanceClientError: If API credentials are missing
        """
        # Get credentials from parameters or environment variables
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "API credentials not provided. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables or pass them as parameters."
            )
        
        self.testnet = testnet
        self.base_url = (
            "https://testnet.binancefuture.com"
            if testnet
            else "https://fapi.binance.com"
        )
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "TradingBot/1.0",
        })
        
        logger.info(f"Binance client initialized (testnet={testnet})")
    
    def _generate_signature(self, data: str) -> str:
        """
        Generate HMAC SHA256 signature for request.
        
        Args:
            data: Request parameters as query string
        
        Returns:
            HMAC SHA256 signature
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            data.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
    
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            params: Request parameters
            signed: Whether request should be signed
        
        Returns:
            JSON response as dictionary
        
        Raises:
            BinanceClientError: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}
        
        try:
            if signed:
                params["timestamp"] = int(time.time() * 1000)
                query_string = urlencode(params)
                params["signature"] = self._generate_signature(query_string)
            
            headers = {"X-MBX-APIKEY": self.api_key}
            
            if method == "GET":
                response = self.session.get(url, params=params, headers=headers, timeout=10)
            elif method == "POST":
                response = self.session.post(url, params=params, headers=headers, timeout=10)
            elif method == "DELETE":
                response = self.session.delete(url, params=params, headers=headers, timeout=10)
            else:
                raise BinanceClientError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            error_msg = f"API request failed: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        leverage: int = 1
    ) -> Dict[str, Any]:
        """
        Place a market or limit order on Binance Futures.
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            order_type: Order type ('MARKET' or 'LIMIT')
            quantity: Order quantity
            price: Price (required for LIMIT orders)
            leverage: Leverage level (default: 1)
        
        Returns:
            Order response from API
        
        Raises:
            BinanceClientError: If order placement fails
        """
        # Set leverage
        self._set_leverage(symbol, leverage)
        
        params = {
            "symbol": symbol,
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }
        
        if order_type.upper() == "LIMIT" and price:
            params["price"] = price
            params["timeInForce"] = "GTC"
        
        logger.info(f"Placing {order_type} order: {side} {quantity} {symbol}")
        
        try:
            response = self._request("POST", "/fapi/v1/order", params=params, signed=True)
            logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
            return response
        except BinanceClientError as e:
            logger.error(f"Failed to place order: {str(e)}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Account information dictionary
        
        Raises:
            BinanceClientError: If request fails
        """
        logger.debug("Fetching account information")
        return self._request("GET", "/fapi/v2/account", signed=True)
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of a specific order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Order status dictionary
        
        Raises:
            BinanceClientError: If request fails
        """
        params = {"symbol": symbol, "orderId": order_id}
        logger.debug(f"Fetching order status: {symbol} {order_id}")
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response
        
        Raises:
            BinanceClientError: If cancellation fails
        """
        params = {"symbol": symbol, "orderId": order_id}
        logger.info(f"Cancelling order: {symbol} {order_id}")
        return self._request("DELETE", "/fapi/v1/order", params=params, signed=True)
    
    def _set_leverage(self, symbol: str, leverage: int) -> None:
        """
        Set leverage for a symbol.
        
        Args:
            symbol: Trading symbol
            leverage: Leverage level
        
        Raises:
            BinanceClientError: If setting leverage fails
        """
        params = {"symbol": symbol, "leverage": leverage}
        try:
            self._request("POST", "/fapi/v1/leverage", params=params, signed=True)
            logger.debug(f"Leverage set to {leverage}x for {symbol}")
        except BinanceClientError as e:
            # Leverage might already be set, log warning but continue
            logger.warning(f"Could not set leverage: {str(e)}")
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """
        Get exchange trading rules and symbols.
        
        Returns:
            Exchange information dictionary
        
        Raises:
            BinanceClientError: If request fails
        """
        logger.debug("Fetching exchange information")
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific trading symbol.
        
        Args:
            symbol: Trading symbol
        
        Returns:
            Symbol information or None if not found
        """
        try:
            exchange_info = self.get_exchange_info()
            for symbol_data in exchange_info.get("symbols", []):
                if symbol_data["symbol"] == symbol:
                    return symbol_data
            return None
        except BinanceClientError:
            return None
    
    def close(self) -> None:
        """Close the HTTP session."""
        self.session.close()
        logger.info("Binance client session closed")

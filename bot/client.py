"""
Binance API client wrapper for Futures trading.
"""
from typing import Any, Dict, List, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

import config
from bot.exceptions import APIError, ConfigurationError, ConnectionError
from bot.logger import logger


class BinanceClient:
    """
    Wrapper around python-binance client for Futures Testnet.
    Provides a clean interface for all API operations with logging.
    """
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        """
        Initialize the Binance client.
        
        Args:
            api_key: Binance API key (defaults to config)
            api_secret: Binance API secret (defaults to config)
            
        Raises:
            ConfigurationError: If API credentials are missing
        """
        self.api_key = api_key or config.API_KEY
        self.api_secret = api_secret or config.API_SECRET
        
        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "API credentials not found. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "environment variables or pass them directly.",
                config_key="API_CREDENTIALS"
            )
        
        self.client = None
        self._connected = False
        
    def connect(self) -> bool:
        """
        Establish connection to Binance Futures Testnet.
        
        Returns:
            True if connection successful
            
        Raises:
            ConnectionError: If connection fails
        """
        try:
            logger.info("Connecting to Binance Futures Testnet...")
            
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True
            )
            
            # Set futures testnet base URL
            self.client.FUTURES_URL = config.TESTNET_BASE_URL
            
            # Test connection by getting server time
            server_time = self.client.futures_time()
            logger.info(
                "Connected to Binance Futures Testnet",
                server_time=server_time.get("serverTime")
            )
            
            self._connected = True
            return True
            
        except BinanceAPIException as e:
            logger.log_api_error("connect", e, e.status_code)
            raise APIError(
                f"Failed to connect: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
        except BinanceRequestException as e:
            logger.log_api_error("connect", e)
            raise ConnectionError(f"Connection failed: {str(e)}")
        except Exception as e:
            logger.log_api_error("connect", e)
            raise ConnectionError(f"Unexpected error during connection: {str(e)}")
    
    def is_connected(self) -> bool:
        """Check if client is connected."""
        return self._connected and self.client is not None
    
    def ensure_connected(self):
        """Ensure client is connected, connect if not."""
        if not self.is_connected():
            self.connect()
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get futures account information.
        
        Returns:
            Account information dictionary
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request("GET", "futures_account")
            result = self.client.futures_account()
            logger.log_api_response("futures_account", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_account", e, e.status_code)
            raise APIError(
                f"Failed to get account info: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_account_balance(self, asset: str = "USDT") -> Dict[str, Any]:
        """
        Get balance for a specific asset.
        
        Args:
            asset: Asset symbol (default: USDT)
            
        Returns:
            Balance information for the asset
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request("GET", "futures_account_balance", {"asset": asset})
            balances = self.client.futures_account_balance()
            
            for balance in balances:
                if balance["asset"] == asset:
                    logger.log_api_response("futures_account_balance", balance)
                    return balance
            
            return {"asset": asset, "balance": "0", "availableBalance": "0"}
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_account_balance", e, e.status_code)
            raise APIError(
                f"Failed to get balance: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get trading rules and info for a symbol.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Symbol information or None if not found
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request("GET", "futures_exchange_info", {"symbol": symbol})
            exchange_info = self.client.futures_exchange_info()
            
            for s in exchange_info.get("symbols", []):
                if s["symbol"] == symbol:
                    logger.log_api_response("futures_exchange_info", s)
                    return s
            
            return None
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_exchange_info", e, e.status_code)
            raise APIError(
                f"Failed to get symbol info: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_current_price(self, symbol: str) -> float:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Current price as float
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request("GET", "futures_symbol_ticker", {"symbol": symbol})
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            price = float(ticker["price"])
            logger.log_api_response("futures_symbol_ticker", ticker)
            return price
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_symbol_ticker", e, e.status_code)
            raise APIError(
                f"Failed to get price: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        time_in_force: str = None,
        stop_price: float = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a new futures order.
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET, LIMIT, STOP, or STOP_MARKET
            quantity: Order quantity
            price: Limit price (required for LIMIT and STOP orders)
            time_in_force: GTC, IOC, or FOK
            stop_price: Stop trigger price (required for STOP and STOP_MARKET orders)
            **kwargs: Additional order parameters
            
        Returns:
            Order response from Binance
            
        Raises:
            APIError: If order creation fails
        """
        self.ensure_connected()
        
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        
        if order_type == "LIMIT":
            if price is None:
                raise APIError("Price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = time_in_force or "GTC"
        
        elif order_type == "STOP":
            if price is None:
                raise APIError("Price is required for STOP orders")
            if stop_price is None:
                raise APIError("Stop price is required for STOP orders")
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force or "GTC"
        
        elif order_type == "STOP_MARKET":
            if stop_price is None:
                raise APIError("Stop price is required for STOP_MARKET orders")
            params["stopPrice"] = stop_price
        
        params.update(kwargs)
        
        try:
            logger.log_api_request("POST", "futures_create_order", params)
            result = self.client.futures_create_order(**params)
            logger.log_api_response("futures_create_order", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_create_order", e, e.status_code)
            raise APIError(
                f"Failed to create order: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response
            
        Raises:
            APIError: If cancellation fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request(
                "DELETE", 
                "futures_cancel_order", 
                {"symbol": symbol, "orderId": order_id}
            )
            result = self.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.log_api_response("futures_cancel_order", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_cancel_order", e, e.status_code)
            raise APIError(
                f"Failed to cancel order: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_open_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """
        Get all open orders.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of open orders
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            params = {"symbol": symbol} if symbol else {}
            logger.log_api_request("GET", "futures_get_open_orders", params)
            
            if symbol:
                result = self.client.futures_get_open_orders(symbol=symbol)
            else:
                result = self.client.futures_get_open_orders()
            
            logger.log_api_response("futures_get_open_orders", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_get_open_orders", e, e.status_code)
            raise APIError(
                f"Failed to get open orders: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of a specific order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            
        Returns:
            Order status information
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request(
                "GET",
                "futures_get_order",
                {"symbol": symbol, "orderId": order_id}
            )
            result = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.log_api_response("futures_get_order", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_get_order", e, e.status_code)
            raise APIError(
                f"Failed to get order status: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )
    
    def get_positions(self, symbol: str = None) -> List[Dict[str, Any]]:
        """
        Get current positions.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of positions
            
        Raises:
            APIError: If API call fails
        """
        self.ensure_connected()
        
        try:
            logger.log_api_request("GET", "futures_position_information", {"symbol": symbol})
            
            if symbol:
                result = self.client.futures_position_information(symbol=symbol)
            else:
                result = self.client.futures_position_information()
            
            logger.log_api_response("futures_position_information", result)
            return result
            
        except BinanceAPIException as e:
            logger.log_api_error("futures_position_information", e, e.status_code)
            raise APIError(
                f"Failed to get positions: {e.message}",
                status_code=e.status_code,
                api_code=e.code
            )

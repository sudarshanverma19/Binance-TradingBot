"""
Order management for the trading bot.
"""
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, Optional

from bot.client import BinanceClient
from bot.validator import InputValidator
from bot.exceptions import OrderError, ValidationError
from bot.logger import logger


class OrderSide(Enum):
    """Order side enumeration."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    """Order type enumeration."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderStatus(Enum):
    """Order status enumeration."""
    NEW = "NEW"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


@dataclass
class OrderResult:
    """Structured order result."""
    success: bool
    order_id: Optional[int] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    quantity: Optional[str] = None
    price: Optional[str] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    error: Optional[str] = None
    raw_response: Optional[Dict] = None
    
    def __str__(self) -> str:
        if self.success:
            return (
                f"Order {self.order_id} - {self.status}\n"
                f"  Symbol: {self.symbol}\n"
                f"  Side: {self.side}\n"
                f"  Type: {self.order_type}\n"
                f"  Quantity: {self.quantity}\n"
                f"  Executed: {self.executed_qty}\n"
                f"  Price: {self.price or 'MARKET'}\n"
                f"  Avg Price: {self.avg_price}"
            )
        return f"Order Failed: {self.error}"


class OrderManager:
    """
    Manages order creation, validation, and execution.
    Provides high-level interface for trading operations.
    """
    
    def __init__(self, client: BinanceClient):
        """
        Initialize OrderManager.
        
        Args:
            client: Connected BinanceClient instance
        """
        self.client = client
        self.validator = InputValidator()
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> OrderResult:
        """
        Place a market order.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
            
        Returns:
            OrderResult with execution details
        """
        try:
            # Validate inputs
            validated_symbol, validated_side, _, validated_qty, _, _, _ = \
                self.validator.validate_order_params(
                    symbol=symbol,
                    side=side,
                    order_type="MARKET",
                    quantity=quantity
                )
            
            # Log order attempt
            logger.log_order("PLACING", {
                "symbol": validated_symbol,
                "side": validated_side,
                "type": "MARKET",
                "quantity": str(validated_qty)
            })
            
            # Execute order
            response = self.client.create_order(
                symbol=validated_symbol,
                side=validated_side,
                order_type="MARKET",
                quantity=float(validated_qty)
            )
            
            # Create result
            result = self._parse_order_response(response)
            logger.log_order_result(response)
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return OrderResult(success=False, error=str(e))
        except Exception as e:
            logger.error(f"Order failed: {e}")
            return OrderResult(success=False, error=str(e))
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC"
    ) -> OrderResult:
        """
        Place a limit order.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
            price: Limit price
            time_in_force: GTC, IOC, or FOK
            
        Returns:
            OrderResult with execution details
        """
        try:
            # Validate inputs
            validated_symbol, validated_side, _, validated_qty, validated_price, validated_tif, _ = \
                self.validator.validate_order_params(
                    symbol=symbol,
                    side=side,
                    order_type="LIMIT",
                    quantity=quantity,
                    price=price,
                    time_in_force=time_in_force
                )
            
            # Log order attempt
            logger.log_order("PLACING", {
                "symbol": validated_symbol,
                "side": validated_side,
                "type": "LIMIT",
                "quantity": str(validated_qty),
                "price": str(validated_price)
            })
            
            # Execute order
            response = self.client.create_order(
                symbol=validated_symbol,
                side=validated_side,
                order_type="LIMIT",
                quantity=float(validated_qty),
                price=float(validated_price),
                time_in_force=validated_tif
            )
            
            # Create result
            result = self._parse_order_response(response)
            logger.log_order_result(response)
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return OrderResult(success=False, error=str(e))
        except Exception as e:
            logger.error(f"Order failed: {e}")
            return OrderResult(success=False, error=str(e))
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
        limit_price: float,
        time_in_force: str = "GTC"
    ) -> OrderResult:
        """
        Place a stop-limit order.
        
        The order will be triggered when the market price reaches stop_price,
        then a limit order will be placed at limit_price.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
            stop_price: Price at which the order is triggered
            limit_price: Limit price for the order once triggered
            time_in_force: GTC, IOC, or FOK
            
        Returns:
            OrderResult with execution details
        """
        try:
            # Validate inputs
            validated_symbol, validated_side, _, validated_qty, validated_price, validated_tif, validated_stop = \
                self.validator.validate_order_params(
                    symbol=symbol,
                    side=side,
                    order_type="STOP",
                    quantity=quantity,
                    price=limit_price,
                    time_in_force=time_in_force,
                    stop_price=stop_price
                )
            
            # Log order attempt
            logger.log_order("PLACING", {
                "symbol": validated_symbol,
                "side": validated_side,
                "type": "STOP",
                "quantity": str(validated_qty),
                "price": str(validated_price),
                "stopPrice": str(validated_stop)
            })
            
            # Execute order
            response = self.client.create_order(
                symbol=validated_symbol,
                side=validated_side,
                order_type="STOP",
                quantity=float(validated_qty),
                price=float(validated_price),
                stop_price=float(validated_stop),
                time_in_force=validated_tif
            )
            
            # Create result
            result = self._parse_order_response(response)
            logger.log_order_result(response)
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return OrderResult(success=False, error=str(e))
        except Exception as e:
            logger.error(f"Order failed: {e}")
            return OrderResult(success=False, error=str(e))
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        time_in_force: str = "GTC",
        stop_price: float = None
    ) -> OrderResult:
        """
        Place an order (unified interface).
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET, LIMIT, or STOP
            quantity: Order quantity
            price: Limit price (required for LIMIT and STOP)
            time_in_force: GTC, IOC, or FOK
            stop_price: Stop trigger price (required for STOP)
            
        Returns:
            OrderResult with execution details
        """
        if order_type.upper() == "MARKET":
            return self.place_market_order(symbol, side, quantity)
        elif order_type.upper() == "LIMIT":
            return self.place_limit_order(symbol, side, quantity, price, time_in_force)
        elif order_type.upper() == "STOP":
            return self.place_stop_limit_order(symbol, side, quantity, stop_price, price, time_in_force)
        else:
            return OrderResult(
                success=False,
                error=f"Unsupported order type: {order_type}"
            )
    
    def cancel_order(self, symbol: str, order_id: int) -> OrderResult:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID to cancel
            
        Returns:
            OrderResult with cancellation status
        """
        try:
            logger.info(f"Cancelling order {order_id} for {symbol}")
            
            response = self.client.cancel_order(symbol, order_id)
            
            result = OrderResult(
                success=True,
                order_id=response.get("orderId"),
                symbol=response.get("symbol"),
                status="CANCELED",
                raw_response=response
            )
            
            logger.info(f"Order {order_id} cancelled successfully")
            return result
            
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return OrderResult(success=False, error=str(e))
    
    def get_order_status(self, symbol: str, order_id: int) -> OrderResult:
        """
        Get current status of an order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            
        Returns:
            OrderResult with current status
        """
        try:
            response = self.client.get_order_status(symbol, order_id)
            return self._parse_order_response(response)
        except Exception as e:
            logger.error(f"Failed to get order status: {e}")
            return OrderResult(success=False, error=str(e))
    
    def get_open_orders(self, symbol: str = None) -> list:
        """
        Get all open orders.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of open orders
        """
        try:
            orders = self.client.get_open_orders(symbol)
            return [self._parse_order_response(o) for o in orders]
        except Exception as e:
            logger.error(f"Failed to get open orders: {e}")
            return []
    
    def _parse_order_response(self, response: Dict[str, Any]) -> OrderResult:
        """
        Parse Binance order response into OrderResult.
        
        Args:
            response: Raw API response
            
        Returns:
            Structured OrderResult
        """
        return OrderResult(
            success=True,
            order_id=response.get("orderId"),
            symbol=response.get("symbol"),
            side=response.get("side"),
            order_type=response.get("type"),
            quantity=response.get("origQty"),
            price=response.get("price"),
            status=response.get("status"),
            executed_qty=response.get("executedQty"),
            avg_price=response.get("avgPrice"),
            raw_response=response
        )
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading pair
            
        Returns:
            Current price or None
        """
        try:
            return self.client.get_current_price(symbol)
        except Exception as e:
            logger.error(f"Failed to get price for {symbol}: {e}")
            return None

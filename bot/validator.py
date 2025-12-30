"""
Input validation for the trading bot.
"""
from decimal import Decimal, InvalidOperation
from typing import Optional, Tuple, Union

import config
from bot.exceptions import ValidationError
from bot.logger import logger


class InputValidator:
    """
    Validates all user inputs for trading operations.
    Ensures data integrity before API calls.
    """
    
    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            
        Returns:
            Validated symbol in uppercase
            
        Raises:
            ValidationError: If symbol is invalid
        """
        if not symbol:
            raise ValidationError("Symbol is required", field="symbol")
        
        symbol = symbol.upper().strip()
        
        if not symbol.isalnum():
            raise ValidationError(
                f"Symbol must be alphanumeric: {symbol}",
                field="symbol"
            )
        
        if symbol not in config.SUPPORTED_SYMBOLS:
            logger.warning(
                f"Symbol {symbol} not in predefined list, proceeding anyway"
            )
        
        return symbol
    
    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side (BUY/SELL).
        
        Args:
            side: Order side
            
        Returns:
            Validated side in uppercase
            
        Raises:
            ValidationError: If side is invalid
        """
        if not side:
            raise ValidationError("Order side is required", field="side")
        
        side = side.upper().strip()
        
        if side not in config.ORDER_SIDES:
            raise ValidationError(
                f"Invalid side '{side}'. Must be one of: {config.ORDER_SIDES}",
                field="side"
            )
        
        return side
    
    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type (MARKET/LIMIT).
        
        Args:
            order_type: Type of order
            
        Returns:
            Validated order type in uppercase
            
        Raises:
            ValidationError: If order type is invalid
        """
        if not order_type:
            raise ValidationError("Order type is required", field="order_type")
        
        order_type = order_type.upper().strip()
        
        if order_type not in config.ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type '{order_type}'. Must be one of: {config.ORDER_TYPES}",
                field="order_type"
            )
        
        return order_type
    
    @staticmethod
    def validate_quantity(quantity: Union[str, float, Decimal]) -> Decimal:
        """
        Validate order quantity.
        
        Args:
            quantity: Order quantity
            
        Returns:
            Validated quantity as Decimal
            
        Raises:
            ValidationError: If quantity is invalid
        """
        if quantity is None:
            raise ValidationError("Quantity is required", field="quantity")
        
        try:
            qty = Decimal(str(quantity))
        except (InvalidOperation, ValueError):
            raise ValidationError(
                f"Invalid quantity format: {quantity}",
                field="quantity"
            )
        
        if qty <= 0:
            raise ValidationError(
                "Quantity must be greater than 0",
                field="quantity"
            )
        
        if qty < Decimal(str(config.MIN_QUANTITY)):
            raise ValidationError(
                f"Quantity {qty} is below minimum {config.MIN_QUANTITY}",
                field="quantity"
            )
        
        if qty > Decimal(str(config.MAX_QUANTITY)):
            raise ValidationError(
                f"Quantity {qty} exceeds maximum {config.MAX_QUANTITY}",
                field="quantity"
            )
        
        return qty
    
    @staticmethod
    def validate_price(price: Union[str, float, Decimal], required: bool = False) -> Optional[Decimal]:
        """
        Validate order price.
        
        Args:
            price: Order price
            required: Whether price is required (for LIMIT orders)
            
        Returns:
            Validated price as Decimal or None
            
        Raises:
            ValidationError: If price is invalid
        """
        if price is None or price == "":
            if required:
                raise ValidationError(
                    "Price is required for LIMIT orders",
                    field="price"
                )
            return None
        
        try:
            p = Decimal(str(price))
        except (InvalidOperation, ValueError):
            raise ValidationError(
                f"Invalid price format: {price}",
                field="price"
            )
        
        if p <= 0:
            raise ValidationError(
                "Price must be greater than 0",
                field="price"
            )
        
        if p < Decimal(str(config.MIN_PRICE)):
            raise ValidationError(
                f"Price {p} is below minimum {config.MIN_PRICE}",
                field="price"
            )
        
        if p > Decimal(str(config.MAX_PRICE)):
            raise ValidationError(
                f"Price {p} exceeds maximum {config.MAX_PRICE}",
                field="price"
            )
        
        return p
    
    @staticmethod
    def validate_stop_price(
        stop_price: Union[str, float, Decimal],
        required: bool = False
    ) -> Optional[Decimal]:
        """
        Validate stop price for stop-limit orders.
        
        Args:
            stop_price: Stop trigger price
            required: Whether stop price is required
            
        Returns:
            Validated stop price as Decimal or None
            
        Raises:
            ValidationError: If stop price is invalid
        """
        if stop_price is None or stop_price == "":
            if required:
                raise ValidationError(
                    "Stop price is required for STOP orders",
                    field="stop_price"
                )
            return None
        
        try:
            sp = Decimal(str(stop_price))
        except (InvalidOperation, ValueError):
            raise ValidationError(
                f"Invalid stop price format: {stop_price}",
                field="stop_price"
            )
        
        if sp <= 0:
            raise ValidationError(
                "Stop price must be greater than 0",
                field="stop_price"
            )
        
        if sp < Decimal(str(config.MIN_PRICE)):
            raise ValidationError(
                f"Stop price {sp} is below minimum {config.MIN_PRICE}",
                field="stop_price"
            )
        
        if sp > Decimal(str(config.MAX_PRICE)):
            raise ValidationError(
                f"Stop price {sp} exceeds maximum {config.MAX_PRICE}",
                field="stop_price"
            )
        
        return sp
    
    @staticmethod
    def validate_time_in_force(tif: str) -> str:
        """
        Validate time in force parameter.
        
        Args:
            tif: Time in force value
            
        Returns:
            Validated time in force
            
        Raises:
            ValidationError: If time in force is invalid
        """
        if not tif:
            return "GTC"  # Default to Good Till Cancel
        
        tif = tif.upper().strip()
        
        if tif not in config.TIME_IN_FORCE_OPTIONS:
            raise ValidationError(
                f"Invalid time in force '{tif}'. Must be one of: {config.TIME_IN_FORCE_OPTIONS}",
                field="time_in_force"
            )
        
        return tif
    
    @classmethod
    def validate_order_params(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Union[str, float, Decimal],
        price: Union[str, float, Decimal] = None,
        time_in_force: str = None,
        stop_price: Union[str, float, Decimal] = None
    ) -> Tuple[str, str, str, Decimal, Optional[Decimal], str, Optional[Decimal]]:
        """
        Validate all order parameters together.
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET, LIMIT, STOP, or STOP_MARKET
            quantity: Order quantity
            price: Order price (required for LIMIT and STOP)
            time_in_force: GTC, IOC, or FOK
            stop_price: Stop trigger price (required for STOP and STOP_MARKET)
            
        Returns:
            Tuple of validated parameters (symbol, side, type, qty, price, tif, stop_price)
            
        Raises:
            ValidationError: If any parameter is invalid
        """
        validated_symbol = cls.validate_symbol(symbol)
        validated_side = cls.validate_side(side)
        validated_type = cls.validate_order_type(order_type)
        validated_qty = cls.validate_quantity(quantity)
        
        # Price is required for LIMIT and STOP orders
        price_required = validated_type in ["LIMIT", "STOP"]
        validated_price = cls.validate_price(price, required=price_required)
        
        # Stop price is required for STOP and STOP_MARKET orders
        stop_price_required = validated_type in ["STOP", "STOP_MARKET"]
        validated_stop_price = cls.validate_stop_price(stop_price, required=stop_price_required)
        
        # Time in force relevant for LIMIT and STOP orders
        if validated_type in ["LIMIT", "STOP"]:
            validated_tif = cls.validate_time_in_force(time_in_force)
        else:
            validated_tif = None
        
        logger.debug(
            "Order parameters validated",
            symbol=validated_symbol,
            side=validated_side,
            type=validated_type,
            quantity=str(validated_qty),
            price=str(validated_price) if validated_price else None,
            stop_price=str(validated_stop_price) if validated_stop_price else None
        )
        
        return (
            validated_symbol,
            validated_side,
            validated_type,
            validated_qty,
            validated_price,
            validated_tif,
            validated_stop_price
        )

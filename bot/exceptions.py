"""
Custom exceptions for the trading bot.
"""


class BotException(Exception):
    """Base exception for all bot-related errors."""
    
    def __init__(self, message: str, code: str = None):
        self.message = message
        self.code = code
        super().__init__(self.message)
    
    def __str__(self):
        if self.code:
            return f"[{self.code}] {self.message}"
        return self.message


class ValidationError(BotException):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, field: str = None):
        self.field = field
        code = "VALIDATION_ERROR"
        super().__init__(message, code)


class APIError(BotException):
    """Raised when Binance API returns an error."""
    
    def __init__(self, message: str, status_code: int = None, api_code: int = None):
        self.status_code = status_code
        self.api_code = api_code
        code = f"API_ERROR_{api_code}" if api_code else "API_ERROR"
        super().__init__(message, code)


class OrderError(BotException):
    """Raised when order placement or management fails."""
    
    def __init__(self, message: str, order_id: str = None):
        self.order_id = order_id
        code = "ORDER_ERROR"
        super().__init__(message, code)


class ConfigurationError(BotException):
    """Raised when configuration is invalid or missing."""
    
    def __init__(self, message: str, config_key: str = None):
        self.config_key = config_key
        code = "CONFIG_ERROR"
        super().__init__(message, code)


class ConnectionError(BotException):
    """Raised when connection to Binance fails."""
    
    def __init__(self, message: str):
        code = "CONNECTION_ERROR"
        super().__init__(message, code)


class InsufficientBalanceError(OrderError):
    """Raised when account has insufficient balance for order."""
    
    def __init__(self, message: str, required: float = None, available: float = None):
        self.required = required
        self.available = available
        super().__init__(message)
        self.code = "INSUFFICIENT_BALANCE"

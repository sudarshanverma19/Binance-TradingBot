"""
Logging configuration and utilities for the trading bot.
"""
import logging
import sys
from datetime import datetime
from typing import Any, Dict, Optional
import json

import config


class BotLogger:
    """
    Centralized logging for the trading bot.
    Logs to both file and console with structured formatting.
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """Singleton pattern to ensure single logger instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize the logger with file and console handlers."""
        if BotLogger._initialized:
            return
            
        self.logger = logging.getLogger("TradingBot")
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        self.logger.handlers = []  # Clear existing handlers
        
        # File handler
        file_handler = logging.FileHandler(config.LOG_FILE, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(config.LOG_FORMAT))
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%H:%M:%S"
        ))
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        BotLogger._initialized = True
    
    def info(self, message: str, **kwargs):
        """Log info level message."""
        self._log(logging.INFO, message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug level message."""
        self._log(logging.DEBUG, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning level message."""
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error level message."""
        self._log(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical level message."""
        self._log(logging.CRITICAL, message, **kwargs)
    
    def _log(self, level: int, message: str, **kwargs):
        """Internal logging method with optional context."""
        if kwargs:
            context = " | " + " | ".join(f"{k}={v}" for k, v in kwargs.items())
            message = message + context
        self.logger.log(level, message)
    
    def log_api_request(self, method: str, endpoint: str, params: Optional[Dict] = None):
        """Log API request details."""
        self.debug(
            f"API Request: {method} {endpoint}",
            params=self._safe_serialize(params)
        )
    
    def log_api_response(self, endpoint: str, response: Any, status_code: int = 200):
        """Log API response details."""
        self.debug(
            f"API Response: {endpoint}",
            status=status_code,
            response=self._safe_serialize(response)[:500]  # Truncate long responses
        )
    
    def log_api_error(self, endpoint: str, error: Exception, status_code: int = None):
        """Log API error details."""
        self.error(
            f"API Error: {endpoint}",
            error=str(error),
            status=status_code
        )
    
    def log_order(self, action: str, order_details: Dict):
        """Log order-related events."""
        self.info(
            f"Order {action}",
            symbol=order_details.get("symbol"),
            side=order_details.get("side"),
            type=order_details.get("type"),
            quantity=order_details.get("quantity"),
            price=order_details.get("price"),
            order_id=order_details.get("orderId")
        )
    
    def log_order_result(self, result: Dict):
        """Log order execution result."""
        status = result.get("status", "UNKNOWN")
        self.info(
            f"Order Result: {status}",
            order_id=result.get("orderId"),
            symbol=result.get("symbol"),
            executed_qty=result.get("executedQty"),
            avg_price=result.get("avgPrice")
        )
    
    def _safe_serialize(self, data: Any) -> str:
        """Safely serialize data to string, masking sensitive info."""
        if data is None:
            return "None"
        try:
            # Mask sensitive fields
            if isinstance(data, dict):
                masked = data.copy()
                sensitive_keys = ["apiKey", "signature", "api_key", "api_secret"]
                for key in sensitive_keys:
                    if key in masked:
                        masked[key] = "***MASKED***"
                return json.dumps(masked, default=str)
            return str(data)
        except Exception:
            return str(data)


# Global logger instance
logger = BotLogger()

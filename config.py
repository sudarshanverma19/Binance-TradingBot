"""
Configuration settings for Binance Futures Trading Bot.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Binance Testnet Configuration
TESTNET_BASE_URL = "https://testnet.binancefuture.com"

# API Credentials (loaded from environment variables for security)
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")

# Trading Configuration
DEFAULT_SYMBOL = "BTCUSDT"
SUPPORTED_SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT", "SOLUSDT"]

# Order Configuration
ORDER_TYPES = ["MARKET", "LIMIT", "STOP", "STOP_MARKET"]
ORDER_SIDES = ["BUY", "SELL"]
TIME_IN_FORCE_OPTIONS = ["GTC", "IOC", "FOK"]  # Good Till Cancel, Immediate or Cancel, Fill or Kill

# Validation Limits
MIN_QUANTITY = 0.001
MAX_QUANTITY = 10000
MIN_PRICE = 0.01
MAX_PRICE = 1000000

# Logging Configuration
LOG_FILE = "trading_bot.log"
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Request Configuration
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3

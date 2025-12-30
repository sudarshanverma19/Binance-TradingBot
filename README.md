# Binance Futures Trading Bot

A command-line trading bot for Binance USDT-M Perpetual Futures (Testnet).

## Features

-  **Market Orders** - Execute instant market buy/sell orders
-  **Limit Orders** - Place limit orders at specific prices
-  **Stop-Limit Orders** - Set stop-loss and take-profit orders
-  **Order Management** - View and cancel open orders
-  **Account Balance** - Check your futures wallet balance
-  **Price Tracking** - Get real-time prices for trading pairs
-  **Position Monitoring** - View your open positions

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/sudarshanverma19/Binance-TradingBot.git
   cd Binance-TradingBot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `config.py` file with your Binance Testnet API credentials:
   ```python
   API_KEY = "your_testnet_api_key"
   API_SECRET = "your_testnet_api_secret"
   ```

## Usage

Run the bot:
```bash
python main.py
```

Navigate through the menu to:
1. Place Market Order
2. Place Limit Order
3. Place Stop-Limit Order
4. View Open Orders
5. Cancel Order
6. Check Account Balance
7. Get Current Price
8. View Positions
9. Exit

## Requirements

- Python 3.7+
- python-binance >= 1.0.19
- python-dotenv >= 1.0.0

## Disclaimer

This bot is configured for **Binance Testnet** only. Always test your strategies with fake money before trading with real funds. Trading cryptocurrencies involves significant risk.


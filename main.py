"""
Main entry point for the Binance Futures Trading Bot.
Command-line interface for user interaction.
"""
import sys
from typing import Optional

import config
from bot import BinanceClient, OrderManager, BotLogger, ValidationError
from bot.exceptions import BotException


# Initialize logger
logger = BotLogger()


def print_banner():
    """Print application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║         Binance Futures Trading Bot (Testnet)                 ║
║                   USDT-M Perpetual Futures                    ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    """Print main menu options."""
    menu = """
┌─────────────────────────────────────┐
│            MAIN MENU                │
├─────────────────────────────────────┤
│  1. Place Market Order              │
│  2. Place Limit Order               │
│  3. Place Stop-Limit Order          │
│  4. View Open Orders                │
│  5. Cancel Order                    │
│  6. Check Account Balance           │
│  7. Get Current Price               │
│  8. View Positions                  │
│  9. Exit                            │
└─────────────────────────────────────┘
"""
    print(menu)


def get_input(prompt: str, required: bool = True, default: str = None) -> Optional[str]:
    """
    Get user input with validation.
    
    Args:
        prompt: Input prompt
        required: Whether input is required
        default: Default value if not required
        
    Returns:
        User input or default
    """
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "
    
    value = input(prompt).strip()
    
    if not value:
        if required and not default:
            print("❌ This field is required.")
            return get_input(prompt.replace(": ", ""), required, default)
        return default
    
    return value


def get_symbol() -> str:
    """Get and validate trading symbol from user."""
    print(f"\nSupported symbols: {', '.join(config.SUPPORTED_SYMBOLS)}")
    return get_input("Enter symbol", default=config.DEFAULT_SYMBOL).upper()


def get_side() -> str:
    """Get and validate order side from user."""
    while True:
        side = get_input("Enter side (BUY/SELL)").upper()
        if side in config.ORDER_SIDES:
            return side
        print(f"❌ Invalid side. Must be one of: {config.ORDER_SIDES}")


def get_quantity() -> float:
    """Get and validate quantity from user."""
    while True:
        try:
            qty = float(get_input("Enter quantity"))
            if qty <= 0:
                print("❌ Quantity must be greater than 0")
                continue
            return qty
        except ValueError:
            print("❌ Invalid quantity. Please enter a number.")


def get_price() -> float:
    """Get and validate price from user."""
    while True:
        try:
            price = float(get_input("Enter price"))
            if price <= 0:
                print("❌ Price must be greater than 0")
                continue
            return price
        except ValueError:
            print("❌ Invalid price. Please enter a number.")


def place_market_order(order_manager: OrderManager):
    """Handle market order placement."""
    print("\n═══ PLACE MARKET ORDER ═══")
    
    symbol = get_symbol()
    side = get_side()
    quantity = get_quantity()
    
    # Show current price
    current_price = order_manager.get_current_price(symbol)
    if current_price:
        print(f"\n📊 Current {symbol} price: ${current_price:,.2f}")
    
    # Confirmation
    print(f"\n📋 Order Summary:")
    print(f"   Symbol: {symbol}")
    print(f"   Side: {side}")
    print(f"   Type: MARKET")
    print(f"   Quantity: {quantity}")
    
    confirm = get_input("\nConfirm order? (yes/no)", default="no")
    if confirm.lower() not in ["yes", "y"]:
        print("❌ Order cancelled.")
        return
    
    print("\n⏳ Placing order...")
    result = order_manager.place_market_order(symbol, side, quantity)
    
    if result.success:
        print("\n✅ ORDER EXECUTED SUCCESSFULLY!")
        print(f"{'─' * 40}")
        print(result)
    else:
        print(f"\n❌ ORDER FAILED: {result.error}")


def place_limit_order(order_manager: OrderManager):
    """Handle limit order placement."""
    print("\n═══ PLACE LIMIT ORDER ═══")
    
    symbol = get_symbol()
    side = get_side()
    quantity = get_quantity()
    
    # Show current price for reference
    current_price = order_manager.get_current_price(symbol)
    if current_price:
        print(f"\n📊 Current {symbol} price: ${current_price:,.2f}")
    
    price = get_price()
    
    print(f"\nTime in Force options: {config.TIME_IN_FORCE_OPTIONS}")
    tif = get_input("Enter time in force", default="GTC").upper()
    
    # Confirmation
    print(f"\n📋 Order Summary:")
    print(f"   Symbol: {symbol}")
    print(f"   Side: {side}")
    print(f"   Type: LIMIT")
    print(f"   Quantity: {quantity}")
    print(f"   Price: ${price:,.2f}")
    print(f"   Time in Force: {tif}")
    
    confirm = get_input("\nConfirm order? (yes/no)", default="no")
    if confirm.lower() not in ["yes", "y"]:
        print("❌ Order cancelled.")
        return
    
    print("\n⏳ Placing order...")
    result = order_manager.place_limit_order(symbol, side, quantity, price, tif)
    
    if result.success:
        print("\n✅ ORDER PLACED SUCCESSFULLY!")
        print(f"{'─' * 40}")
        print(result)
    else:
        print(f"\n❌ ORDER FAILED: {result.error}")


def get_stop_price() -> float:
    """Get and validate stop price from user."""
    while True:
        try:
            price = float(get_input("Enter stop price (trigger price)"))
            if price <= 0:
                print("❌ Stop price must be greater than 0")
                continue
            return price
        except ValueError:
            print("❌ Invalid price. Please enter a number.")


def place_stop_limit_order(order_manager: OrderManager):
    """Handle stop-limit order placement."""
    print("\n═══ PLACE STOP-LIMIT ORDER ═══")
    print("ℹ️  Stop-Limit: Order triggers at stop price, then places limit order")
    
    symbol = get_symbol()
    side = get_side()
    quantity = get_quantity()
    
    # Show current price for reference
    current_price = order_manager.get_current_price(symbol)
    if current_price:
        print(f"\n📊 Current {symbol} price: ${current_price:,.2f}")
        if side == "BUY":
            print("   💡 For BUY stop-limit: stop price should be ABOVE current price")
        else:
            print("   💡 For SELL stop-limit: stop price should be BELOW current price")
    
    stop_price = get_stop_price()
    limit_price = get_price()
    
    print(f"\nTime in Force options: {config.TIME_IN_FORCE_OPTIONS}")
    tif = get_input("Enter time in force", default="GTC").upper()
    
    # Confirmation
    print(f"\n📋 Order Summary:")
    print(f"   Symbol: {symbol}")
    print(f"   Side: {side}")
    print(f"   Type: STOP-LIMIT")
    print(f"   Quantity: {quantity}")
    print(f"   Stop Price: ${stop_price:,.2f} (trigger)")
    print(f"   Limit Price: ${limit_price:,.2f} (execution)")
    print(f"   Time in Force: {tif}")
    
    confirm = get_input("\nConfirm order? (yes/no)", default="no")
    if confirm.lower() not in ["yes", "y"]:
        print("❌ Order cancelled.")
        return
    
    print("\n⏳ Placing stop-limit order...")
    result = order_manager.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price, tif)
    
    if result.success:
        print("\n✅ STOP-LIMIT ORDER PLACED SUCCESSFULLY!")
        print(f"{'─' * 40}")
        print(result)
    else:
        print(f"\n❌ ORDER FAILED: {result.error}")


def view_open_orders(order_manager: OrderManager):
    """Display all open orders."""
    print("\n═══ OPEN ORDERS ═══")
    
    symbol = get_input("Enter symbol (or press Enter for all)", required=False)
    
    orders = order_manager.get_open_orders(symbol if symbol else None)
    
    if not orders:
        print("\n📭 No open orders found.")
        return
    
    print(f"\n📋 Found {len(orders)} open order(s):")
    print(f"{'─' * 60}")
    
    for order in orders:
        if order.success:
            print(f"\nOrder ID: {order.order_id}")
            print(f"  Symbol: {order.symbol}")
            print(f"  Side: {order.side}")
            print(f"  Type: {order.order_type}")
            print(f"  Qty: {order.quantity}")
            print(f"  Price: {order.price}")
            print(f"  Status: {order.status}")


def cancel_order(order_manager: OrderManager):
    """Handle order cancellation."""
    print("\n═══ CANCEL ORDER ═══")
    
    symbol = get_symbol()
    
    while True:
        try:
            order_id = int(get_input("Enter order ID"))
            break
        except ValueError:
            print("❌ Invalid order ID. Please enter a number.")
    
    confirm = get_input(f"Cancel order {order_id}? (yes/no)", default="no")
    if confirm.lower() not in ["yes", "y"]:
        print("❌ Cancellation aborted.")
        return
    
    result = order_manager.cancel_order(symbol, order_id)
    
    if result.success:
        print(f"\n✅ Order {order_id} cancelled successfully!")
    else:
        print(f"\n❌ Failed to cancel order: {result.error}")


def check_balance(client: BinanceClient):
    """Display account balance."""
    print("\n═══ ACCOUNT BALANCE ═══")
    
    try:
        balance = client.get_account_balance("USDT")
        print(f"\n💰 USDT Balance:")
        print(f"   Total: {float(balance.get('balance', 0)):,.2f} USDT")
        print(f"   Available: {float(balance.get('availableBalance', 0)):,.2f} USDT")
    except Exception as e:
        print(f"\n❌ Failed to get balance: {e}")


def get_current_price(order_manager: OrderManager):
    """Get and display current price."""
    print("\n═══ CURRENT PRICE ═══")
    
    symbol = get_symbol()
    price = order_manager.get_current_price(symbol)
    
    if price:
        print(f"\n📊 {symbol}: ${price:,.2f}")
    else:
        print(f"\n❌ Failed to get price for {symbol}")


def view_positions(client: BinanceClient):
    """Display current positions."""
    print("\n═══ POSITIONS ═══")
    
    try:
        positions = client.get_positions()
        
        # Filter positions with non-zero amounts
        active_positions = [
            p for p in positions 
            if float(p.get("positionAmt", 0)) != 0
        ]
        
        if not active_positions:
            print("\n📭 No active positions.")
            return
        
        print(f"\n📋 Active Positions:")
        print(f"{'─' * 60}")
        
        for pos in active_positions:
            symbol = pos.get("symbol")
            amount = float(pos.get("positionAmt", 0))
            entry_price = float(pos.get("entryPrice", 0))
            unrealized_pnl = float(pos.get("unRealizedProfit", 0))
            
            side = "LONG" if amount > 0 else "SHORT"
            pnl_symbol = "🟢" if unrealized_pnl >= 0 else "🔴"
            
            print(f"\n{symbol} ({side})")
            print(f"  Amount: {abs(amount)}")
            print(f"  Entry Price: ${entry_price:,.2f}")
            print(f"  {pnl_symbol} Unrealized PnL: ${unrealized_pnl:,.2f}")
            
    except Exception as e:
        print(f"\n❌ Failed to get positions: {e}")


def main():
    """Main application entry point."""
    print_banner()
    
    # Initialize client
    try:
        logger.info("Starting Binance Futures Trading Bot...")
        
        client = BinanceClient()
        client.connect()
        
        order_manager = OrderManager(client)
        
        print("✅ Connected to Binance Futures Testnet")
        
    except BotException as e:
        print(f"\n❌ Failed to initialize: {e}")
        logger.error(f"Initialization failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        logger.error(f"Unexpected initialization error: {e}")
        sys.exit(1)
    
    # Main loop
    while True:
        try:
            print_menu()
            choice = get_input("Select option (1-9)")
            
            if choice == "1":
                place_market_order(order_manager)
            elif choice == "2":
                place_limit_order(order_manager)
            elif choice == "3":
                place_stop_limit_order(order_manager)
            elif choice == "4":
                view_open_orders(order_manager)
            elif choice == "5":
                cancel_order(order_manager)
            elif choice == "6":
                check_balance(client)
            elif choice == "7":
                get_current_price(order_manager)
            elif choice == "8":
                view_positions(client)
            elif choice == "9":
                print("\n👋 Goodbye! Happy trading!")
                logger.info("Bot shutdown by user")
                break
            else:
                print("❌ Invalid option. Please select 1-9.")
            
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            logger.info("Bot interrupted by user")
            break
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            print(f"\n❌ Error: {e}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()

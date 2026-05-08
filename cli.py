import click
from rich.console import Console
from rich.table import Table
from bot.client import get_client
from bot.orders import get_order_manager
from bot.account import get_account_manager
from bot.validators import (
    validate_symbol, validate_side, validate_type, 
    validate_quantity, validate_price, validate_stop_price
)
from bot.logger import logger

console = Console()

@click.command()
@click.option("--symbol", "-s", help="Trading pair (e.g., BTCUSDT)")
@click.option("--side", "-d", type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="Order side")
@click.option("--type", "-t", "order_type", type=click.Choice(["MARKET", "LIMIT", "STOP"], case_sensitive=False), help="Order type")
@click.option("--quantity", "-q", type=float, help="Quantity to trade")
@click.option("--price", "-p", type=float, help="Price (required for LIMIT/STOP orders)")
@click.option("--stop-price", "-sp", type=float, help="Stop Price (required for STOP orders)")
@click.option("--test-connection", is_flag=True, help="Test the connection and exit")
@click.option("--balance", "-b", is_flag=True, help="Show available USDT balance")
@click.option("--open-orders", "-o", is_flag=True, help="List current open orders")
def trade(symbol, side, order_type, quantity, price, stop_price, test_connection, balance, open_orders):
    """
    🚀 Binance Futures Trading Bot CLI
    Place Market and Limit orders on the Futures Testnet.
    """
    try:
        # 0. Connection Test
        if test_connection:
            client_wrapper = get_client()
            if client_wrapper.test_connection():
                console.print("[bold green]Success![/] Connection to Binance Demo API is working.")
            else:
                console.print("[bold red]Failed![/] Could not connect to Binance Demo API.")
            return

        # 0.1 Balance Check
        if balance:
            client_wrapper = get_client()
            account_manager = get_account_manager(client_wrapper)
            summary = account_manager.get_account_summary()
            
            table = Table(title="Binance Futures Account Balance (/fapi/v3/balance)", title_style="bold magenta")
            table.add_column("Field", style="cyan")
            table.add_column("Value", style="yellow", justify="right")
            
            table.add_row("Total Wallet Balance", f"{summary['balance']:.2f} USDT")
            table.add_row("Cross Wallet Balance", f"{summary['cross_wallet_balance']:.2f} USDT")
            pnl_style = "bold green" if summary['unrealized_pnl'] >= 0 else "bold red"
            table.add_row("Cross Unrealized PnL", f"[{pnl_style}]{summary['unrealized_pnl']:.2f} USDT[/]")
            table.add_row("Available Balance", f"{summary['available_balance']:.2f} USDT")
            table.add_row("Max Withdraw Amount", f"{summary['max_withdraw']:.2f} USDT")
            
            console.print(table)
            return

        # 0.2 List Open Orders
        if open_orders:
            client_wrapper = get_client()
            account_manager = get_account_manager(client_wrapper)
            orders = account_manager.get_open_orders(symbol=symbol)
            
            if not orders:
                console.print(f"[bold yellow]No open orders found{' for ' + symbol if symbol else ''}.[/]")
                return

            table = Table(title=f"Open Orders {'(' + symbol + ')' if symbol else ''}", title_style="bold magenta")
            table.add_column("Symbol", style="cyan")
            table.add_column("Side", style="bold")
            table.add_column("Price", style="yellow")
            table.add_column("Qty", style="white")
            table.add_column("Order ID", style="dim")

            for o in orders:
                # Handle both standard (origQty/price) and algo (quantity/price) fields
                qty = o.get('origQty') or o.get('quantity')
                price_val = o.get('price') or o.get('stopPrice')
                
                table.add_row(
                    o['symbol'],
                    o['side'],
                    str(price_val),
                    str(qty),
                    str(o.get('orderId') or o.get('algoId'))
                )
            console.print(table)
            return

        # 1. Validation
        if not symbol or not side or not order_type or quantity is None:
            raise click.UsageError("Missing required options: --symbol, --side, --type, --quantity. (Or use --balance / --open-orders)")

        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_type(order_type)
        quantity = validate_quantity(quantity)
        price = validate_price(price, order_type)
        stop_price = validate_stop_price(stop_price, order_type)

        # 2. Display Order Summary
        table = Table(title="Order Request Summary", title_style="bold magenta")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="yellow")
        table.add_row("Symbol", symbol)
        table.add_row("Side", side)
        table.add_row("Type", order_type)
        table.add_row("Quantity", str(quantity))
        if price:
            table.add_row("Price", str(price))
        if stop_price:
            table.add_row("Stop Price", str(stop_price))
        
        console.print(table)

        # 3. Execution
        client_wrapper = get_client()
        order_manager = get_order_manager(client_wrapper)
        
        response = order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )

        # 4. Success Output
        success_table = Table(title="Order Response Details", title_style="bold green")
        success_table.add_column("Field", style="cyan")
        success_table.add_column("Value", style="white")
        
        success_table.add_row("Order ID", str(response.get("orderId")))
        success_table.add_row("Status", str(response.get("status")))
        success_table.add_row("Executed Qty", str(response.get("executedQty")))
        success_table.add_row("Avg Price", str(response.get("avgPrice", "N/A")))
        
        console.print(success_table)
        logger.info(f"Order {response.get('orderId')} processed successfully.")

    except Exception as e:
        # Error handling is mostly covered in the modules, but we catch top-level here for CLI UX
        console.print(f"[bold red]Error:[/] {e}")

if __name__ == "__main__":
    trade()

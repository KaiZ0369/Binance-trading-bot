from typing import Optional, Dict, Any
from binance.exceptions import BinanceAPIException
from bot.client import BinanceFuturesClient
from bot.logger import logger

class OrderManager:
    """Handles order placement logic on Binance Futures."""

    def __init__(self, client_wrapper: BinanceFuturesClient):
        self.client = client_wrapper.client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generic order placement function with structured error handling.
        """
        logger.info(f"Preparing {side} {order_type} order for [bold cyan]{symbol}[/] (Qty: {quantity})")
        
        try:
            params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
            }

            if order_type == "LIMIT":
                params["price"] = price
                params["timeInForce"] = "GTC"  # Good Till Cancelled
            
            if order_type == "STOP":
                params["price"] = price
                params["stopPrice"] = stop_price
                params["timeInForce"] = "GTC"

            if order_type == "STOP_MARKET":
                params["stopPrice"] = stop_price

            # Execute API call
            response = self.client.futures_create_order(**params)
            logger.debug(f"Full API Response: {response}")
            
            # Extract ID and Status (handle both standard and algorithmic orders)
            order_id = response.get('orderId') or response.get('algoId')
            status = response.get('status') or response.get('algoStatus')
            
            logger.info(f"[bold green]Order Placed Successfully![/] OrderID: {order_id}")
            
            # Normalize response for the CLI
            return {
                "orderId": order_id,
                "status": status,
                "executedQty": response.get('executedQty', '0.00'),
                "avgPrice": response.get('avgPrice', 'N/A'),
                "type": response.get('orderType', order_type)
            }

        except BinanceAPIException as e:
            logger.error(f"[bold red]Binance API Error:[/] {e.message} (Code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"[bold red]Unexpected Error:[/] {e}")
            raise

def get_order_manager(client_wrapper: BinanceFuturesClient):
    return OrderManager(client_wrapper)

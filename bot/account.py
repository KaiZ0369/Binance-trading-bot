from typing import List, Dict, Any
from bot.client import BinanceFuturesClient
from bot.logger import logger

class AccountManager:
    """Handles account-related queries like balance and open orders."""

    def __init__(self, client_wrapper: BinanceFuturesClient):
        self.client = client_wrapper.client

    def get_account_summary(self) -> Dict[str, Any]:
        """Fetches account balance using /fapi/v3/balance endpoint."""
        try:
            balances = self.client.futures_account_balance()
            usdt_data = next((b for b in balances if b['asset'] == 'USDT'), {})
            
            summary = {
                "balance": float(usdt_data.get('balance', 0)),
                "cross_wallet_balance": float(usdt_data.get('crossWalletBalance', 0)),
                "unrealized_pnl": float(usdt_data.get('crossUnPnl', 0)),
                "available_balance": float(usdt_data.get('availableBalance', 0)),
                "max_withdraw": float(usdt_data.get('maxWithdrawAmount', 0)),
            }
            return summary
        except Exception as e:
            logger.error(f"Failed to fetch account summary: {e}")
            raise

    def get_open_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Fetches a list of open orders for a specific symbol or all symbols."""
        try:
            # 1. Fetch standard open orders
            standard_orders = self.client.futures_get_open_orders(symbol=symbol)
            
            # 2. Fetch algorithmic open orders (like STOP orders)
            algo_orders = []
            try:
                # Some API versions/environments use this for STOP/TAKE_PROFIT
                algo_resp = self.client.futures_get_open_algo_orders(symbol=symbol)
                if isinstance(algo_resp, dict):
                    algo_orders = algo_resp.get('orders', [])
                elif isinstance(algo_resp, list):
                    algo_orders = algo_resp
            except Exception:
                # If the endpoint is not available, just skip
                pass

            # 3. Combine and normalize
            all_orders = standard_orders + algo_orders
            return all_orders
        except Exception as e:
            logger.error(f"Failed to fetch open orders: {e}")
            raise

def get_account_manager(client_wrapper: BinanceFuturesClient):
    return AccountManager(client_wrapper)

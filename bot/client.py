import os
from binance.client import Client
from dotenv import load_dotenv
from bot.logger import logger

# Load environment variables from .env
load_dotenv()

class BinanceFuturesClient:
    """Wrapper for Binance Futures Client (USDT-M)."""
    
    BASE_URL = "https://demo-fapi.binance.com"

    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            logger.error("[bold red]API Key or Secret missing in .env file![/]")
            raise ValueError("API Credentials not found.")

        try:
            # Initialize client and explicitly set the Demo API URL
            self.client = Client(self.api_key, self.api_secret, testnet=True)
            self.client.FUTURES_URL = self.BASE_URL
            logger.info(f"Initialized Binance Futures Client (Demo: {self.BASE_URL})")
        except Exception as e:
            logger.error(f"Failed to initialize Binance Client: {e}")
            raise

    def test_connection(self):
        """Tests the connection by fetching account information."""
        try:
            account_info = self.client.futures_account()
            logger.info("[bold green]Connection Successful![/] Fetched account data.")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

# Instance for easy import
def get_client():
    return BinanceFuturesClient()

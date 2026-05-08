from bot.client import get_client
from bot.logger import logger

def main():
    try:
        client_wrapper = get_client()
        if client_wrapper.test_connection():
            logger.info("Ready to place orders!")
        else:
            logger.warning("Client initialized but connection test failed.")
    except Exception as e:
        logger.error(f"Test script failed: {e}")

if __name__ == "__main__":
    main()

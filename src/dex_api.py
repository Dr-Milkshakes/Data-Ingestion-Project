# src/dex_api.py

import requests
import logging
from typing import Dict, Any

BASE_URL = "https://api.dexscreener.com/latest/dex"


class DexScreenerClient:
    """
    Client for interacting with the Dexscreener API.
    """

    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def _get(self, endpoint: str) -> Dict[str, Any]:
        """
        Internal helper for GET requests with error handling.
        """
        url = f"{BASE_URL}/{endpoint}"
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as exc:
            logging.error(f"API request failed: {exc}")
            raise

    def search_pairs(self, query: str) -> Dict[str, Any]:
        """
        Search for trading pairs using a query string (e.g. 'ETH', 'USDT').
        """
        return self._get(f"search?q={query}")

    def get_pair(self, chain: str, pair_address: str) -> Dict[str, Any]:
        """
        Fetch a specific trading pair by chain and pair address.
        """
        return self._get(f"pairs/{chain}/{pair_address}")

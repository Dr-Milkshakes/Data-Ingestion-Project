# src/transform.py

from typing import Dict, Any, List
from datetime import datetime, timezone


def extract_pairs(raw_response: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract and normalize trading pair data from Dexscreener API response.
    """
    pairs = []

    for pair in raw_response.get("pairs", []):
        normalized = {
            "chain_name": pair.get("chainId"),
            "dex_name": pair.get("dexId"),
            "pair_address": pair.get("pairAddress"),

            # Base token
            "base_token_address": pair.get("baseToken", {}).get("address"),
            "base_token_symbol": pair.get("baseToken", {}).get("symbol"),
            "base_token_name": pair.get("baseToken", {}).get("name"),

            # Quote token
            "quote_token_address": pair.get("quoteToken", {}).get("address"),
            "quote_token_symbol": pair.get("quoteToken", {}).get("symbol"),
            "quote_token_name": pair.get("quoteToken", {}).get("name"),

            # Market metrics
            "price_usd": _safe_float(pair.get("priceUsd")),
            "liquidity_usd": _safe_float(pair.get("liquidity", {}).get("usd")),
            "volume_24h": _safe_float(pair.get("volume", {}).get("h24")),
            "price_change_24h": _safe_float(pair.get("priceChange", {}).get("h24")),
            "txns_24h": pair.get("txns", {}).get("h24", {}).get("buys", 0)
                         + pair.get("txns", {}).get("h24", {}).get("sells", 0),

            "observation_time": datetime.now(timezone.utc),
            "ingestion_time": datetime.now(timezone.utc),
        }
        pairs.append(normalized)
        # Skip invalid records
        if not normalized["pair_address"] or not normalized["chain_name"]:
            continue

        if normalized["price_usd"] <= 0:
            continue

    return pairs


def _safe_float(value: Any) -> float:
    """
    Safely convert values to float.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

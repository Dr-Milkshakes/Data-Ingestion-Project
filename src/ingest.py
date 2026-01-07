# src/ingest.py

import os
import logging
from dex_api import DexScreenerClient
from transform import extract_pairs
from db import PostgresDB

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():
    logging.info("Starting Dexscreener ingestion pipeline")

    client = DexScreenerClient()
    db = PostgresDB()

    try:
        # Example search query
        QUERY = os.getenv("DEX_QUERY", "ETH")
        raw_data = client.search_pairs(QUERY)

        logging.info("Transforming raw data")
        records = extract_pairs(raw_data)

        if not records:
            logging.warning("No records found")
            return

        logging.info(f"Inserting {len(records)} records into database")
        db.insert_market_metrics(records)

        logging.info("Ingestion completed successfully")

    except Exception as exc:
        logging.error(f"Pipeline failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2.extras import execute_values
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class PostgresDB:
    """
    PostgreSQL database handler with:
    - Automatic database creation
    - Automatic table creation
    """

    def __init__(self):
        self.db_name = os.getenv("DB_NAME")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "5432")

        # Ensure DB exists
        self._ensure_database_exists()

        # Connect to target DB
        self.conn = psycopg2.connect(
            dbname=self.db_name,
            user=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
        )
        self.conn.autocommit = True

        # Ensure tables exist
        self._ensure_tables_exist()

    # --------------------------------------------------
    # DATABASE CREATION
    # --------------------------------------------------

    def _ensure_database_exists(self):
        """
        Creates the database if it does not exist.
        """
        temp_conn = psycopg2.connect(
            dbname="postgres",
            user=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
        )
        temp_conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        with temp_conn.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (self.db_name,),
            )
            exists = cursor.fetchone()

            if not exists:
                cursor.execute(f'CREATE DATABASE "{self.db_name}"')
                print(f"Database '{self.db_name}' created.")
            else:
                print(f"Database '{self.db_name}' already exists.")

        temp_conn.close()

    # --------------------------------------------------
    # TABLE CREATION
    # --------------------------------------------------

    def _ensure_tables_exist(self):
        """
        Creates required tables if they do not exist.
        """
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    AND table_name = 'market_metrics'
                );
            """)
            exists = cursor.fetchone()[0]

            if not exists:
                cursor.execute(self._create_market_metrics_table())
                print("Table 'market_metrics' created.")
            else:
                print("Table 'market_metrics' already exists.")

    def _create_market_metrics_table(self) -> str:
        """
        Returns SQL for creating the market_metrics table
        with uniqueness constraints.
        """
        return """
        CREATE TABLE market_metrics (
            metric_id SERIAL PRIMARY KEY,

            pair_address TEXT NOT NULL,
            chain_name TEXT NOT NULL,
            dex_name TEXT,

            base_token_symbol TEXT,
            quote_token_symbol TEXT,

            price_usd NUMERIC(20, 8),
            liquidity_usd NUMERIC(20, 2),
            volume_24h NUMERIC(20, 2),
            price_change_24h NUMERIC(10, 4),
            txns_24h INTEGER,

            observation_time TIMESTAMP WITH TIME ZONE NOT NULL,
            ingestion_time TIMESTAMP WITH TIME ZONE NOT NULL,

            CONSTRAINT unique_pair_time
                UNIQUE (pair_address, observation_time)
        );

        CREATE INDEX idx_market_metrics_pair_address
            ON market_metrics(pair_address);

        CREATE INDEX idx_market_metrics_chain_name
            ON market_metrics(chain_name);

        CREATE INDEX idx_market_metrics_observation_time
            ON market_metrics(observation_time);
        """

    # --------------------------------------------------
    # DATA INSERTION
    # --------------------------------------------------

    def insert_market_metrics(self, records: List[Dict[str, Any]]) -> None:
        """
        Insert market metrics records.
        """
        query = """
            INSERT INTO market_metrics (
                pair_address,
                chain_name,
                dex_name,
                base_token_symbol,
                quote_token_symbol,
                price_usd,
                liquidity_usd,
                volume_24h,
                price_change_24h,
                txns_24h,
                observation_time,
                ingestion_time
            ) VALUES %s
            ON CONFLICT (pair_address, observation_time)
            DO NOTHING;
        """

        values = [
            (
                r["pair_address"],
                r["chain_name"],
                r["dex_name"],
                r["base_token_symbol"],
                r["quote_token_symbol"],
                r["price_usd"],
                r["liquidity_usd"],
                r["volume_24h"],
                r["price_change_24h"],
                r["txns_24h"],
                r["observation_time"],
                r["ingestion_time"],
            )
            for r in records
        ]

        with self.conn.cursor() as cursor:
            execute_values(cursor, query, values)

    # --------------------------------------------------
    # CLEANUP
    # --------------------------------------------------

    def close(self):
        self.conn.close()

# DexScreener Market Metrics Ingestion Pipeline
*Project Overview*

This project implements a Python-based data ingestion pipeline that fetches cryptocurrency market data from the DexScreener API and stores it in a PostgreSQL database.

The pipeline is designed to be:

- Safe against duplicate data

- Automatically self-initialising (database & table creation)

- Efficient for batch inserts

- Suitable as a foundational data engineering portfolio project

## What This Project Does

- Fetches trading pair data from the DexScreener API

- Transforms raw API responses into structured records

- Automatically creates the required database table if missing

- Inserts data in batches using PostgreSQL

- Prevents duplicate records using SQL constraints

## Technologies Used

Python

PostgreSQL

psycopg2

DexScreener public API

python-dotenv

## Project Structure
src/
├── dex_api.py       # DexScreener API client
├── transform.py     # Data transformation logic
├── db.py            # Database connection, table creation, inserts
├── ingest.py        # Pipeline entry point
│
├── .env             # Environment variables (ignored by git)
├── .env.example     # Example environment variables
├── requirements.txt
└── README.md

Environment Configuration

Database credentials are loaded from a .env file.

.env.example
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=dex_data
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password


Copy this file to .env and fill in your actual credentials.

## Database Design
Table: market_metrics

This project uses a single table to store time-series market data.

## Purpose

Store one snapshot per trading pair per observation time

Avoid duplicates without manual checks

Keep ingestion logic simple and robust

## Schema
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

    observation_time TIMESTAMPTZ NOT NULL,
    ingestion_time TIMESTAMPTZ NOT NULL,

    CONSTRAINT unique_pair_time
        UNIQUE (pair_address, observation_time)
);


Indexes are also created on:

pair_address

chain_name

observation_time

Duplicate Handling Strategy

Duplicate data is prevented at the database level using a composite unique constraint:

UNIQUE (pair_address, observation_time)


Insert statements use:

ON CONFLICT (pair_address, observation_time) DO NOTHING


This ensures:

Idempotent ingestion

No pipeline crashes

No duplicate records

## How to Run the Pipeline

Install dependencies:

pip install -r requirements.txt


Configure your .env file

Ensure PostgreSQL is running

Run the ingestion pipeline:

python src/ingest.py


This project demonstrates:

- Safe PostgreSQL interaction with psycopg2

- Time-series table design

- Use of SQL constraints for data integrity

- Batch inserts using execute_values

- Environment-based configuration management

- Basic production-style ingestion patterns

## Scope Clarification

This project intentionally uses one denormalised table

No ORM (SQLAlchemy) is used

Schema creation is handled programmatically

Normalisation and warehouse modelling are out of scope for this stage
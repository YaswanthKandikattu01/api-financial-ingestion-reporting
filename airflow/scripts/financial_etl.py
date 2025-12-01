"""
ETL logic for financial data ingestion from a REST API into PostgreSQL.

This module is imported and used by the Airflow DAG.
"""

import os
import logging
from datetime import datetime
from typing import List, Dict

import requests
import psycopg2
import psycopg2.extras

logger = logging.getLogger(__name__)

FINANCIAL_API_BASE_URL = os.getenv("FINANCIAL_API_BASE_URL", "https://www.alphavantage.co/query")
FINANCIAL_API_KEY = os.getenv("FINANCIAL_API_KEY", "demo")

PG_HOST = os.getenv("PG_HOST", "postgres")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_DB = os.getenv("PG_DB", "finance")
PG_USER = os.getenv("PG_USER", "airflow")
PG_PASSWORD = os.getenv("PG_PASSWORD", "airflow")


def get_db_connection():
    conn = psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASSWORD,
    )
    return conn


def fetch_active_symbols() -> List[Dict]:
    """Fetch active symbols from the symbols table."""
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT id, symbol FROM symbols WHERE active = TRUE;")
            rows = cur.fetchall()
            return list(rows)
    finally:
        conn.close()


def call_financial_api(symbol: str) -> Dict:
    """
    Call an example financial API (Alpha Vantage TIME_SERIES_DAILY_ADJUSTED style).
    You can adapt this to any provider by changing the URL/params/response parsing.
    """
    params = {
        "function": "TIME_SERIES_DAILY_ADJUSTED",
        "symbol": symbol,
        "apikey": FINANCIAL_API_KEY,
        "outputsize": "compact",
    }
    resp = requests.get(FINANCIAL_API_BASE_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data


def parse_time_series_daily(symbol: str, api_response: Dict) -> List[Dict]:
    """
    Parse a TIME_SERIES_DAILY_ADJUSTED style response into a list of rows.
    Each row: { 'price_date', 'open', 'high', 'low', 'close', 'volume' }
    """
    # Attempt to auto-detect the time series key
    ts_key = None
    for key in api_response.keys():
        if "Time Series" in key:
            ts_key = key
            break

    if not ts_key or ts_key not in api_response:
        logger.warning("Time series key not found in API response for symbol %s", symbol)
        return []

    series = api_response[ts_key]
    rows = []
    for date_str, metrics in series.items():
        try:
            price_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            continue

        row = {
            "price_date": price_date,
            "open": float(metrics.get("1. open", 0)) if metrics.get("1. open") else None,
            "high": float(metrics.get("2. high", 0)) if metrics.get("2. high") else None,
            "low": float(metrics.get("3. low", 0)) if metrics.get("3. low") else None,
            "close": float(metrics.get("4. close", 0)) if metrics.get("4. close") else None,
            "volume": int(metrics.get("6. volume", 0)) if metrics.get("6. volume") else None,
        }
        rows.append(row)

    return rows


def upsert_price_history(symbol_id: int, rows: List[Dict]):
    """Upsert OHLCV data into price_history table."""
    if not rows:
        return

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            for r in rows:
                cur.execute(
                    """
                    INSERT INTO price_history (symbol_id, price_date, open, high, low, close, volume)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (symbol_id, price_date)
                    DO UPDATE SET
                        open = EXCLUDED.open,
                        high = EXCLUDED.high,
                        low = EXCLUDED.low,
                        close = EXCLUDED.close,
                        volume = EXCLUDED.volume,
                        created_at = NOW();
                    """,
                    (
                        symbol_id,
                        r["price_date"],
                        r["open"],
                        r["high"],
                        r["low"],
                        r["close"],
                        r["volume"],
                    ),
                )
        conn.commit()
    finally:
        conn.close()


def run_financial_ingestion(**context):
    """
    Main entrypoint for Airflow task.
    - Reads active symbols
    - Fetches daily OHLCV from API
    - Parses and upserts into Postgres
    """
    logger.info("Starting financial ingestion ETL")
    symbols = fetch_active_symbols()
    logger.info("Found %d active symbols", len(symbols))

    for s in symbols:
        sid = s["id"]
        sym = s["symbol"]
        logger.info("Fetching data for symbol %s (id=%s)", sym, sid)

        try:
            data = call_financial_api(sym)
            rows = parse_time_series_daily(sym, data)
            logger.info("Parsed %d daily rows for %s", len(rows), sym)
            upsert_price_history(sid, rows)
        except Exception as exc:
            logger.exception("Error processing symbol %s: %s", sym, exc)
            # Continue with next symbol instead of failing all
            continue

    logger.info("Financial ingestion ETL completed")

"""
Airflow DAG: API-based financial data ingestion into PostgreSQL.

Schedule:
- Default: run once per day (can be changed to hourly or more frequent).

Steps:
1) Ensure schema/tables exist (handled by db/init.sql at container start).
2) Run Python ETL (API → Postgres) for all active symbols.
"""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from financial_etl import run_financial_ingestion

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="financial_ingestion_dag",
    description="Ingest financial OHLCV data from REST API into PostgreSQL",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
) as dag:

    run_ingestion = PythonOperator(
        task_id="run_financial_ingestion",
        python_callable=run_financial_ingestion,
        provide_context=True,
    )

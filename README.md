# API-Based Financial Data Ingestion & Reporting System

This project shows how to build an **end-to-end financial data platform** that:

- Pulls data from a **REST API** (stocks/crypto/FX etc.)
- Orchestrates ingestion with **Apache Airflow**
- Stores data in **PostgreSQL**
- Exposes it to **Power BI** for reporting
- Is fully containerized with **Docker & Docker Compose**

## Tech Stack

- Python (requests, psycopg2, pandas)
- Apache Airflow (scheduling/orchestration)
- REST API (pluggable – Alpha Vantage / Finnhub / any provider)
- PostgreSQL (data warehouse / reporting DB)
- Power BI (dashboards)
- Docker & Docker Compose
- Git (for version control – this repo)

---

## High-Level Architecture

```text
          +---------------------+
          |   Financial API     |
          | (e.g. Alpha Vantage)|
          +----------+----------+
                     |
              REST (JSON)
                     |
                     v
            Airflow DAG (Python)
        - Extract market data via API
        - Transform / normalize in Python
        - Load into PostgreSQL (fact & dim tables)
                     |
                     v
           PostgreSQL Reporting DB
           - price_history
           - symbols
           - daily_summary
                     |
                     v
          Power BI / SQL Analytics
```

---

## Repository Structure

```text
.
├── airflow/
│   ├── dags/
│   │   └── financial_ingestion_dag.py   # Main Airflow DAG
│   ├── requirements.txt                 # Extra Python deps for Airflow
│   └── scripts/
│       └── financial_etl.py             # Python ETL logic (API → Postgres)
├── db/
│   └── init.sql                         # Creates schema & seed reference data
├── sql/
│   ├── sample_queries.sql               # Example analytics queries
│   └── views.sql                        # Optional reporting views
├── powerbi/
│   └── README.md                        # How to connect Power BI to Postgres
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## How it Works (Simple Explanation)

1. **Airflow DAG** runs every X minutes/hours.
2. A Python task calls the **financial REST API** (e.g. for AAPL, TSLA, BTC-USD).
3. The response is cleaned and normalized (symbol, date, open, high, low, close, volume).
4. Data is **upserted into PostgreSQL** tables (`symbols`, `price_history`).
5. Optional aggregate table / view (`daily_summary`) is built for reporting.
6. **Power BI connects directly to Postgres** and uses SQL/views for dashboards.

---

## Running Locally with Docker

### 1. Prerequisites

- Docker & Docker Compose installed
- A financial API key (e.g. Alpha Vantage, Finnhub, Twelve Data, etc.)

### 2. Environment Variables

Create a `.env` file in the project root:

```env
POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=finance
AIRFLOW__CORE__FERNET_KEY=your_fernet_key_here
AIRFLOW__WEBSERVER__SECRET_KEY=your_secret_here

FINANCIAL_API_BASE_URL=https://www.alphavantage.co/query
FINANCIAL_API_KEY=your_api_key_here
```

Generate a fernet key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 3. Start the stack

```bash
docker compose up -d
```

This starts:

- `postgres` – DB on `localhost:5434`
- `airflow-webserver` – UI at `http://localhost:8080`
- `airflow-scheduler`

### 4. Initialize Airflow user (if needed)

```bash
docker compose exec airflow-webserver airflow db upgrade
docker compose exec airflow-webserver airflow users create   --username airflow --password airflow --firstname Air --lastname Flow   --role Admin --email admin@example.com
```

Then log in at `http://localhost:8080`.

### 5. Configure Connection & Variables

In Airflow UI:

- Create **Postgres connection**:
  - Conn Id: `finance_postgres`
  - Conn Type: Postgres
  - Host: `postgres`
  - Port: `5432`
  - Schema: `finance`
  - User: `airflow`
  - Password: `airflow`

- Set environment variables via `.env` (already used inside containers).

### 6. Enable DAG

Enable the DAG named: **`financial_ingestion_dag`** and trigger it manually or wait for the schedule.

---

## Power BI Integration

See `powerbi/README.md` for:

- How to connect Power BI Desktop to Postgres
- Example visuals: price trend, volume trend, daily returns, top movers

---

## How to Talk About This Project

Example resume line:

> Built an API-driven financial data ingestion and reporting platform using
> Python, Airflow, PostgreSQL, and Power BI. Automated REST-based data
> collection for multiple tickers, stored normalized OHLCV history in Postgres,
> and exposed it to self-service BI dashboards.

---

## Next Steps (Optional Enhancements)

- Add **backfill DAG** for historical data by date range
- Add **alerts** if API fails or data is stale
- Add **sector & fundamentals** tables
- Cache responses to S3 for data lake integration

Update this README with your **name** and **GitHub link** before pushing.

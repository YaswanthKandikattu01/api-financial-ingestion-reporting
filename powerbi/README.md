# Power BI Integration

This folder explains how to connect **Power BI Desktop** to the PostgreSQL
database used by this project and build basic financial dashboards.

## 1. Connect to PostgreSQL

1. Open **Power BI Desktop**.
2. Click **Get Data → More...**.
3. Search for **PostgreSQL database**.
4. Server: `localhost`
5. Database: `finance`
6. Port: `5434` (as exposed by docker-compose).
7. Provide credentials:
   - User: `airflow`
   - Password: `airflow`

> Note: You may need to install the Npgsql provider if prompted by Power BI.

## 2. Select Tables / Views

Recommended objects to load:

- `symbols`
- `price_history`
- `v_latest_prices`
- `v_daily_returns`

(Ensure you've run `sql/views.sql` in the database to create the views.)

## 3. Build Visuals

Examples:

1. **Line chart – Price over time**
   - Axis: `price_date`
   - Values: `close`
   - Legend: `symbol`
   - Data: `price_history`

2. **Bar chart – Latest price by symbol**
   - Axis: `symbol`
   - Values: `close`
   - Data: `v_latest_prices`

3. **Line chart – Daily returns**
   - Axis: `price_date`
   - Values: `daily_return`
   - Legend: `symbol`
   - Data: `v_daily_returns`

4. **Card – Latest close for AAPL**
   - Field: `close` from `v_latest_prices`
   - Filter: `symbol = "AAPL"`

## 4. Refresh Strategy

In a real setup:

- Airflow would run the ingestion DAG on a schedule (e.g. hourly).
- Power BI would refresh data from Postgres on a schedule via Power BI Service.
- Together, this forms an automated **API → DB → BI** reporting loop.

You can describe this integration in interviews as:

> Exposed normalized OHLCV price history and calculated returns from Postgres
> to Power BI, enabling near real-time financial dashboards with scheduled
> data refresh and reproducible SQL-based transformations.

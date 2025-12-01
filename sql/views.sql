-- Optional reporting views for BI tools like Power BI

CREATE OR REPLACE VIEW v_latest_prices AS
SELECT s.symbol,
       s.name,
       ph.price_date,
       ph.close,
       ph.volume
FROM symbols s
JOIN price_history ph
  ON ph.symbol_id = s.id
WHERE (s.id, ph.price_date) IN (
  SELECT symbol_id, MAX(price_date)
  FROM price_history
  GROUP BY symbol_id
);

CREATE OR REPLACE VIEW v_daily_returns AS
WITH ordered AS (
  SELECT
    s.symbol,
    ph.symbol_id,
    ph.price_date,
    ph.close,
    LAG(ph.close) OVER (PARTITION BY ph.symbol_id ORDER BY ph.price_date) AS prev_close
  FROM price_history ph
  JOIN symbols s ON s.id = ph.symbol_id
)
SELECT
  symbol,
  price_date,
  CASE
    WHEN prev_close IS NULL OR prev_close = 0 THEN NULL
    ELSE (close - prev_close) / prev_close
  END AS daily_return
FROM ordered;

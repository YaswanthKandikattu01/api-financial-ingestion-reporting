-- Example analytics queries for financial reporting

-- 1. Get latest close price per symbol
SELECT s.symbol,
       ph.price_date,
       ph.close AS latest_close
FROM symbols s
JOIN price_history ph
  ON ph.symbol_id = s.id
WHERE ph.price_date = (
  SELECT MAX(price_date) FROM price_history WHERE symbol_id = s.id
)
ORDER BY s.symbol;

-- 2. Last 30 days close prices for AAPL
SELECT price_date, close
FROM price_history ph
JOIN symbols s ON s.id = ph.symbol_id
WHERE s.symbol = 'AAPL'
  AND price_date >= CURRENT_DATE - INTERVAL '30 days'
ORDER BY price_date;

-- 3. Average daily volume in the last 30 days per symbol
SELECT s.symbol,
       AVG(volume) AS avg_volume_30d
FROM price_history ph
JOIN symbols s ON s.id = ph.symbol_id
WHERE price_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY s.symbol
ORDER BY avg_volume_30d DESC;

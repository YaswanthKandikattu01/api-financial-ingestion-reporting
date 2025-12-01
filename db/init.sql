-- Initial schema for financial data reporting

CREATE TABLE IF NOT EXISTS symbols (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255),
    asset_type VARCHAR(50),
    active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS price_history (
    id BIGSERIAL PRIMARY KEY,
    symbol_id INTEGER NOT NULL REFERENCES symbols(id),
    price_date DATE NOT NULL,
    open NUMERIC,
    high NUMERIC,
    low NUMERIC,
    close NUMERIC,
    volume BIGINT,
    created_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_symbol_date UNIQUE(symbol_id, price_date)
);

-- Seed some symbols (you can adjust)
INSERT INTO symbols (symbol, name, asset_type, active)
VALUES
  ('AAPL', 'Apple Inc.', 'EQUITY', TRUE),
  ('MSFT', 'Microsoft Corporation', 'EQUITY', TRUE),
  ('GOOGL', 'Alphabet Inc.', 'EQUITY', TRUE)
ON CONFLICT (symbol) DO NOTHING;

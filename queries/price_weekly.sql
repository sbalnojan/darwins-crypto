-- Weekly closing price in USD, last ~60 weeks.
-- Used by: #2 structural downtrend, #4 volatility, #5 overheated, Level 2.
SELECT
    date_trunc('week', timestamp) AS week,
    max_by(price, timestamp) AS price_usd
FROM prices.day
WHERE blockchain = '{{chain}}'
  AND contract_address = {{token_address}}
  AND timestamp >= now() - interval '420' day
GROUP BY 1
ORDER BY 1

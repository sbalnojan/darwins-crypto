-- Daily DEX volume and unique traders (by transaction sender), last 30 days.
-- Counting distinct senders, not trades, keeps bots trading with themselves from inflating it.
-- Used by: #8 insufficient liquidity.
SELECT
    block_date AS day,
    sum(amount_usd) AS volume_usd,
    count(DISTINCT tx_from) AS unique_traders
FROM dex.trades
WHERE blockchain = '{{chain}}'
  AND block_date >= current_date - interval '30' day
  AND block_date < current_date
  AND (token_bought_address = {{token_address}} OR token_sold_address = {{token_address}})
GROUP BY 1
ORDER BY 1

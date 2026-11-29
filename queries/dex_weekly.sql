-- Weekly DEX volume in USD and in tokens, last ~60 weeks.
-- volume_usd / token_amount over 52 weeks = the average price DEX buyers and sellers paid.
-- Used by: #5 overheated.
SELECT
    date_trunc('week', block_date) AS week,
    sum(amount_usd) AS volume_usd,
    sum(CASE WHEN token_bought_address = {{token_address}} THEN token_bought_amount
             ELSE token_sold_amount END) AS token_amount,
    count(DISTINCT tx_from) AS unique_traders
FROM dex.trades
WHERE blockchain = '{{chain}}'
  AND block_date >= now() - interval '420' day
  AND (token_bought_address = {{token_address}} OR token_sold_address = {{token_address}})
  AND amount_usd IS NOT NULL
GROUP BY 1
ORDER BY 1

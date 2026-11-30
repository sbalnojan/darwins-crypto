-- Top 25 holders by share of supply, with exchange and contract flags.
-- Used by: #6 pegs and control (top-10 share, excluding exchanges and contracts).
-- No date filter, on purpose: a balance is the sum of every transfer in and out since launch.
-- See "Cost" in docs/rules.md.
WITH moves AS (
    SELECT "to" AS address, amount AS delta
    FROM tokens.transfers
    WHERE blockchain = '{{chain}}' AND contract_address = {{token_address}}
    UNION ALL
    SELECT "from" AS address, -amount AS delta
    FROM tokens.transfers
    WHERE blockchain = '{{chain}}' AND contract_address = {{token_address}}
),
balances AS (
    SELECT address, sum(delta) AS balance
    FROM moves
    WHERE address NOT IN (0x0000000000000000000000000000000000000000,
                          0x000000000000000000000000000000000000dead)
    GROUP BY 1
    HAVING sum(delta) > 0
),
total AS (SELECT sum(balance) AS supply FROM balances)
SELECT
    b.address,
    b.balance / t.supply AS share,
    c.cex_name AS exchange,
    ct.address IS NOT NULL AS is_contract
FROM balances b
CROSS JOIN total t
LEFT JOIN cex.addresses c ON c.blockchain = '{{chain}}' AND c.address = b.address
LEFT JOIN {{chain}}.creation_traces ct ON ct.address = b.address
ORDER BY share DESC
LIMIT 25

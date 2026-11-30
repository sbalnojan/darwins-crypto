-- Weekly mints and burns, and the running supply they add up to.
-- Used by: #4 erratic supply policy, #7 net dilution (info).
-- No date filter, on purpose: supply is the running sum of every mint and burn since launch, so a
-- window would get the level wrong. Only mint and burn rows are read. See "Cost" in docs/rules.md.
WITH flows AS (
    SELECT
        date_trunc('week', block_date) AS week,
        sum(CASE WHEN "from" = 0x0000000000000000000000000000000000000000 THEN amount ELSE 0 END) AS minted,
        sum(CASE WHEN "to" IN (0x0000000000000000000000000000000000000000,
                               0x000000000000000000000000000000000000dead) THEN amount ELSE 0 END) AS burned
    FROM tokens.transfers
    WHERE blockchain = '{{chain}}'
      AND contract_address = {{token_address}}
      AND ("from" = 0x0000000000000000000000000000000000000000
           OR "to" IN (0x0000000000000000000000000000000000000000,
                       0x000000000000000000000000000000000000dead))
    GROUP BY 1
)
SELECT
    week,
    minted,
    burned,
    sum(minted - burned) OVER (ORDER BY week) AS supply
FROM flows
ORDER BY week

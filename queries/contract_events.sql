-- Has the token contract ever paused, blacklisted or frozen anyone?
-- Only events actually emitted show up; a contract that can pause but never did looks clean.
-- Used by: #1 exit risk.
-- No date filter, on purpose: a pause or freeze at any point shows the contract can do it.
-- See "Cost" in docs/rules.md.
WITH sigs AS (
    SELECT name, keccak(to_utf8(name)) AS topic0
    FROM (VALUES ('Paused(address)'), ('Blacklisted(address)'), ('AddedBlackList(address)'),
                 ('Frozen(address)'), ('AddressFrozen(address,bool,address)')) AS t(name)
)
SELECT s.name AS event, count(*) AS n
FROM {{chain}}.logs l
JOIN sigs s ON l.topic0 = s.topic0
WHERE l.contract_address = {{token_address}}
GROUP BY 1
ORDER BY 2 DESC

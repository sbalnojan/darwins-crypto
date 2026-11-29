# The rules

The philosophy in [`philosophy.md`](philosophy.md), as checks the notebook can run. One token at a time, measured in USD. All thresholds are drafts.

## Global rules

- One FAIL in Level 1 excludes the token for 13 weeks. The clock restarts if the condition comes back.
- Missing data means skip.
- A great score elsewhere never makes up for a failed exclusion.
- A check that isn't built yet shows as info and never decides.
- The LLM never changes a verdict or a threshold.

## Level 1: the eight exclusions

| # | Exclusion | Reject if (draft) | v1? |
|---|---|---|---|
| 1 | Exit risk | Token can freeze, pause or blacklist; flows from sanctioned addresses; exploit or bridge hack in the last 26 weeks | Contract flags only |
| 2 | Structural downtrend | 12-month USD return ≤ 0, or price below 40-week MA. Under 52 weeks of history = missing = skip | Yes |
| 3 | Dilution overhang | > 10% of circulating supply unlocks in the next 13 weeks, or treasury sold > 2% of supply in 13 weeks | v2 |
| 4 | Erratic supply policy | Unscheduled mints/burns > 5% of supply in 26 weeks; 2+ issuance-schedule changes in 26 weeks; weekly vol > 2× its 1-year median | Yes |
| 5 | Overheated | Price > 75% above its 52-week DEX volume-weighted average price (a stand-in for what holders paid). Tokens with fee revenue also: market cap / annual fees in the top quartile analyzed | Price vs. holders' cost only |
| 6 | Pegs and control | Stablecoin, wrapped or bridged; mint authority or admin key without timelock; top-10 holders (excl. exchanges, contracts) > 40% | Yes |
| 7 | Net dilution | Issuance minus what reaches holders (fees, buybacks, burns) > 10% a year, or > 3% a year while 13-week momentum is 0–5% | v2 |
| 8 | Insufficient liquidity | 30-day average DEX volume < $1M a day, or < 500 unique traders a day | Yes |

Notes:

- **#5:** most tokens have no cash flows to value them on. "Far above what holders paid" is the honest way to avoid overpaying, and it keeps valuation a guardrail, not a buy signal.
- **#6:** a token run by one admin key or a few wallets can be changed or dumped at will.
- **#7:** a token pays nothing just for holding it. If issuance outpaces what flows back to holders, holding it costs money. The rule is stricter when momentum is weak.

## Level 2: quality

All must hold: 12-month return > 0, price above 40-week MA, 13-week return > 0, price above 13-week SMA.

## Level 3: fair price

#5 is the guardrail. Valuation is never a buy signal.

## Level 4: optional ranking across tokens analyzed

S = 0.50·R13w + 0.25·R26w + 0.25·R52w − 0.30·R(net dilution) − 0.20·R(gap to holders' cost)

# The rules

The philosophy in [`philosophy.md`](philosophy.md), as checks the notebook can run. One token at a time, measured in USD. All thresholds are drafts.

## Global rules

- One FAIL in Level 1 excludes the token for 13 weeks. The clock restarts if the condition comes back.
- Missing data means skip. A judge that answers "unknown" counts as missing.
- A great score elsewhere never makes up for a failed exclusion.
- Facts that aren't onchain come from web lookups: one LLM call with web search per fact, with sources. A value filled in by hand in a token's `overrides.json` wins over a lookup.
- LLM judges answer one question each, with a fixed rubric, and their answers are cached with the token. The chat agent never changes a verdict.

## Level 1: the nine exclusions

| # | Exclusion | Reject if (draft) | Data |
|---|---|---|---|
| 1 | Exit risk | Token can freeze, pause or blacklist; exploit or bridge hack in the last 26 weeks | Dune (pause/blacklist events) + web lookup (can it freeze? exploits?) |
| 2 | No turnarounds | 12-month USD return ≤ 0, or price below its 40-week moving average. Under 52 weeks of history = missing = skip | Dune |
| 3 | Dilution overhang | > 10% of circulating supply unlocks in the next 13 weeks, or treasury sold > 2% of supply in 13 weeks | Web lookup |
| 4 | Erratic supply policy | Unscheduled mints/burns > 5% of supply in 26 weeks; 2+ issuance-schedule changes in 26 weeks | Dune (mints, burns) + web lookup (schedule changes) |
| 5 | Overheated | Price > 75% above its 52-week DEX volume-weighted average price (a stand-in for what holders paid). Market cap / annual fees is shown alongside | Dune; fees by web lookup |
| 6 | Pegs and control | Stablecoin, wrapped or bridged; mint authority or admin key without timelock; top-10 holders (excl. exchanges, contracts) > 40% | Web lookup (peg, control) + Dune (holders) |
| 7 | Net dilution | Supply growth over 52 weeks, net of burns, minus what flows back to holders (fee sharing, buybacks) > 10% a year | Dune (supply) + web lookup (holder payouts) |
| 8 | Insufficient liquidity | 30-day average DEX volume < $1M a day, or < 500 unique traders a day | Dune |
| 9 | No long-term foundation | Any of three LLM judges says fail: **foundational idea** (a real problem that will still matter in ten years, and the token is needed), **people** (identifiable, accountable, with a building track record), **organisation** (company, foundation or working DAO with years of runway) | LLM judges |

Notes:

- **#2:** Prasad avoids turnarounds. A token that is down over a year, or below its long-term average, is asking me to bet on one.
- **#4:** volatility is not risk; changes to the supply are.
- **#5:** most tokens have no cash flows to value them on. "Far above what holders paid" is the honest way to avoid overpaying, and it keeps valuation a guardrail, not a buy signal.
- **#6:** a token run by one admin key or a few wallets can be changed or dumped at will.
- **#7:** a token pays nothing just for holding it. If issuance outpaces what flows back to holders, holding it costs money.
- **#9:** Prasad avoids new companies and fast-changing industries. Crypto is both, so instead of avoiding it the rule demands a clear long-term basis.

## Level 2: quality (six LLM judges)

Each criterion is its own LLM call, scored 0–5 against a rubric (`crypto_filter/judges.py`):

| Criterion | Prasad's version | Token version |
|---|---|---|
| Durable advantage | Strong competitive advantages | Network effects, liquidity, integrations, switching costs |
| Real economics | High return on capital | Real fees from real users, above emissions |
| No leverage | Minimal or no debt | No reliance on borrowing, recursive collateral or token sales |
| Aligned, honest stewards | No dubious promoters, aligned owners | No misleading users, insider dumping or governance against holders |
| Slow-changing core | Slow-changing industries | Same core purpose for years |
| Spread-out dependencies | Fragmented customers and suppliers | No single partner, chain, whale or subsidy |

**Quality score** = sum of scores ÷ 30 × 100. Passes at **≥ 60** with **no criterion ≤ 1**. More than one "unknown" = missing = skip.

## Level 3: fair price

#5 is the guardrail. Valuation is never a buy signal.

## Level 4: optional ranking across tokens analyzed

Highest quality score first; ties broken by the smaller gap to holders' cost.

## Cost

Three of the six Dune queries read a token's whole history, with no date filter, on purpose:

- `supply_weekly`: supply is the running sum of every mint and burn since launch, so a window gets the level wrong.
- `holders_top`: a balance is the sum of every transfer in and out since launch.
- `contract_events`: a pause or freeze at any point shows the contract can do it.

That's the price of getting supply, holders and exit risk right, and it's paid once per token: the results are cached, and nothing reruns until I fetch the token again. Measured on UNI, one of the oldest and busiest ERC-20 tokens, all six queries together cost about 52 credits. Younger tokens have less history and cost less.


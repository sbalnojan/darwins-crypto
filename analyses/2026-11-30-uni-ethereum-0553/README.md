# UNI · excluded until 2027-03-01

ethereum · `0x1f9840a85d5af5bf1d1762f925bdaddc4201f984` · as of 2026-11-30 · data fetched 2026-11-29T21:19:33+00:00 · saved 2026-11-30 05:53 UTC

## My notes

_Example record: saved from the notebook on 30 Nov 2026 to show what the log looks like. No notes of mine yet._

## Verdict

**EXCLUDED until 2027-03-01.**

- 2 · No turnarounds: 12-month -24.1%; price $4.66 vs 40-week MA $4.64
- 9 · Long-term foundation: foundational idea: fail; people: pass; organisation: pass

Quality: **67/100**.

## Exclusions

| # | Exclusion | What it means here | Found | Rule | Status |
|---|---|---|---|---|---|
| 1 | Exit risk | I avoid tokens that could leave me unable to sell: UNI has never blocked transfers or frozen balances, cannot do either, and had no exploit in the last 26 weeks. | never paused, blacklisted or froze anyone; can't pause, freeze or blacklist; no exploit in the last 26 weeks | none allowed | **PASS** |
| 2 | No turnarounds | I avoid betting on turnarounds: UNI fails because it fell 24.1% over 12 months, even though its $4.66 price is above its $4.64 40-week average. | 12-month -24.1%; price $4.66 vs 40-week MA $4.64 | > 0 and above MA | **FAIL** |
| 3 | Dilution overhang | I watch for new supply that could drive the price down: 0.8% of UNI’s supply unlocks in the next 13 weeks, but treasury sales are unknown. | 0.8% of supply unlocks in the next 13 weeks | ≤ 10% unlocking; ≤ 2% sold | **PASS** |
| 4 | Erratic supply policy | I avoid sudden changes to supply: over 26 weeks, unscheduled creation or removal affected 0.0% of UNI’s supply, and its issuance schedule changed 0 times. | unscheduled mints/burns 0.0% of supply in 26 weeks; 0 issuance-schedule changes in 26 weeks | ≤ 5% minted/burned; < 2 changes | **PASS** |
| 5 | Overheated | I avoid buying after prices run too far ahead: UNI is 8.6% below its 52-week average price of $5.10 on decentralized exchanges. | price -8.6% vs 52-week DEX average price $5.10 | ≤ +75% | **PASS** |
| 6 | Pegs and control | I avoid fixed prices, sudden changes by those in charge, and concentrated ownership: UNI has no peg, minting changes face a 48-hour delay, and the top 10 eligible wallets hold 11.8%. | admin or minter behind a timelock; top-10 wallets hold 11.8% (excl. exchanges, contracts) | no peg; timelock; ≤ 40% | **PASS** |
| 7 | Net dilution | I avoid supply growth that shrinks my share: after token removals, UNI’s supply fell 11.5% over 52 weeks, with 0.0% paid to holders. | supply -11.5% over 52 weeks (net of burns), minus 0.0% paid to holders = -11.5% | ≤ 10% a year | **PASS** |
| 8 | Insufficient liquidity | I want to be able to sell without pushing the price down: over 30 days, UNI averaged $7.9M in daily trading on decentralized exchanges and 929 distinct traders a day. | 30-day avg DEX volume $7.9M a day; 929 unique traders a day | ≥ $1M; ≥ 500 | **PASS** |
| 9 | Long-term foundation | I avoid tokens the product can do without: UNI fails because users can trade without it, even though the people and organisation pass. | foundational idea: fail; people: pass; organisation: pass | all three pass | **FAIL** |

### Notes and sources

- **1** · web lookup: As of November 30, 2026, the verified Ethereum UNI contract has no mechanism to pause transfers, freeze balances, or blacklist addresses; its privileged role can only mint tokens within the contract’s limits and change the minter address.
- **1** · web lookup: No qualifying exploit was reported in the 26 weeks ending November 30, 2026; UNI was stolen in the October 29 Binance hack, but the breach was in Binance’s exchange wallets, not the UNI contract, Uniswap’s contracts or treasury, or a bridge holding UNI.
- **3** · web lookup: The UNIfication growth-budget contract is scheduled to unlock 5 million UNI on January 1, 2027, about 0.824% of the 606.98 million UNI circulating on November 30, 2026. ([duni.cowrie.pro](https://duni.cowrie.pro/docs/q3-2026))
- **3** · Treasury sales unknown; not counted.
- **4** · web lookup: From June 1 through November 30, 2026, no change to Ethereum UNI’s issuance schedule was enacted: the 2% annual minting allowance remained unused, and the June 25 tokenomics overhaul was only a request for comment.
- **5** · Info: market cap $4.13B is 5× its annual fees ($900.2M, web lookup).
- **6** · web lookup: Checked November 30, 2026: Ethereum UNI’s token contract is not upgradeable, and only Uniswap governance can mint new UNI or appoint a new minter, through a timelock with a minimum delay of 48 hours. ([ethbeat.org](https://ethbeat.org/defi/projects/uniswapv3))
- **7** · web lookup: As of November 30, 2026, Uniswap protocol fees and net Unichain sequencer fees fund UNI burns rather than direct payouts or fee-funded staking rewards for UNI holders. ([developers.uniswap.org](https://developers.uniswap.org/docs/ecosystem/governance/uni?utm_source=openai))
- **9** · Foundational idea: Uniswap solves a durable problem: trading tokens without relying on a centralized exchange. UNI has a real role in governance and fee burns, but users do not need it to swap or provide liquidity, so it fails the test of whether the token is necessary for the core product. ([blog.uniswap.org](https://blog.uniswap.org/what-is-uniswap?utm_source=openai))

## Exclusion 9: long-term foundation

**Foundational idea: fail** (high confidence). Uniswap solves a durable problem: trading tokens without relying on a centralized exchange. UNI has a real role in governance and fee burns, but users do not need it to swap or provide liquidity, so it fails the test of whether the token is necessary for the core product. ([blog.uniswap.org](https://blog.uniswap.org/what-is-uniswap?utm_source=openai))

- Uniswap launched on Ethereum mainnet on November 2, 2018. By the September 16, 2020 UNI announcement, the protocol had already processed more than $20 billion in trades. ([blog.uniswap.org](https://blog.uniswap.org/uniswap-history?utm_source=openai))
- UNI gives holders voting power over the treasury and protocol fee switch. UNIfication, approved on December 26, 2025, directed protocol fees toward burning UNI without making UNI a requirement for traders. ([blog.uniswap.org](https://blog.uniswap.org/uni))

**People: pass** (high confidence). Hayden Adams is an identifiable founder with a documented leadership role, and Uniswap Labs has continued shipping protocol upgrades years after UNI launched. Adams also publicly sponsored a governance proposal that UNI holders approved and executed, demonstrating continued involvement without conflating Labs with token-holder governance. ([cftc.gov](https://www.cftc.gov/media/14956/IAC_minutes082026/download?utm_source=openai))

- November 2, 2018: Adams deployed the original Uniswap protocol on Ethereum mainnet. ([blog.uniswap.org](https://blog.uniswap.org/uniswap-history?utm_source=openai))
- January 31, 2025: Uniswap Labs launched v4, a major protocol upgrade built with community contributors. ([blog.uniswap.org](https://blog.uniswap.org/uniswap-v4-is-here?utm_source=openai))
- December 29, 2025: UNI governance executed the UNIfication proposal, which Adams co-authored, as onchain Proposal #93. ([blog.uniswap.org](https://blog.uniswap.org/unification?utm_source=openai))
- August 20, 2026: CFTC meeting minutes identify Adams as CEO of Uniswap Labs. On October 22, 2026, Labs announced that its v4 aggregator hooks were live. ([cftc.gov](https://www.cftc.gov/media/14956/IAC_minutes082026/download?utm_source=openai))

**Organisation: pass** (high confidence). Uniswap has an operating development company in Uniswap Labs and a legally structured DAO in DUNI that funds development under a services agreement. The two-year budget is already paying out, and the DAO holds substantial reserves beyond that commitment, although those reserves are concentrated in UNI. ([duni.cowrie.pro](https://duni.cowrie.pro/docs/q3-2026?utm_source=openai))

- DUNI is a Wyoming decentralized unincorporated nonprofit association. Its unaudited financial statements report 270.2 million UNI in its governance-controlled treasury as of September 30, 2026. ([duni.cowrie.pro](https://duni.cowrie.pro/?utm_source=openai))
- The December 2025 UNIfication proposal approved 40 million UNI over two years for protocol growth and development under a services agreement with Uniswap Labs. DUNI recorded the third 5 million UNI payment on July 14, 2026. ([duni.cowrie.pro](https://duni.cowrie.pro/docs/q3-2026?utm_source=openai))
- On November 16, 2026, Uniswap Labs published a concrete proposal to upgrade the v4 protocol fee system, showing ongoing development work. ([gov.uniswap.org](https://gov.uniswap.org/t/temp-check-upgrade-the-v4-protocol-fee-system/26348?utm_source=openai))

## Quality

| Question | Score | Why |
|---|---|---|
| Durable advantage | 3/5 | Uniswap’s liquidity and wallet integrations reinforce each other: better execution attracts order flow, which gives liquidity providers a reason to stay, and a fork cannot copy that order flow merely by copying the code. The advantage is real but contested: integrations are nonexclusive, routers can send trades to better-priced rivals, and PancakeSwap already operates at comparable scale. ([blog.uniswap.org](https://blog.uniswap.org/metamask-integrates-uniswap-api-for-native-swaps)) |
| Real economics | 3/5 | Uniswap earns recurring fees from real swaps, and the protocol’s share benefits UNI holders indirectly through burns rather than cash distributions. The verified recurring burns do not clearly exceed ongoing UNI-funded spending, and the one-time treasury burn does not count as revenue. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-unification-proposal/25881/1?utm_source=openai)) |
| No leverage | 3/5 | Uniswap’s core exchange uses liquidity supplied by depositors and does not structurally depend on borrowing or recursive collateral. But its approved growth budget is funded in UNI, and the Foundation’s disclosed cash and stablecoin holdings do not establish a multi-year runway for protocol development without relying on UNI. ([developers.uniswap.org](https://developers.uniswap.org/docs/get-started/concepts/how-uniswap-works?utm_source=openai)) |
| Aligned, honest stewards | 3/5 | The December 2025 vote to direct protocol fees toward UNI burns is concrete evidence of holder alignment. But the last-minute postponement of the 2024 fee vote and the rapid sale of a 2021 treasury grant raise transparency and oversight concerns; neither establishes insider dumping. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-temp-check-protocol-fee-expansion-eight-more-chains-and-remaining-mainnet-v3-pools/26035?utm_source=openai)) |
| Slow-changing core | 5/5 | Since 2018, Uniswap’s core product has remained decentralized token swaps funded by liquidity pools. Its upgrades changed how those pools work, and fee-funded burns changed UNI’s economics, but neither replaced the exchange’s core purpose or UNI’s governance role. ([support.uniswap.org](https://support.uniswap.org/hc/en-us/articles/7425482965517-Uniswap-v2-v3-and-v4?utm_source=openai)) |
| Spread-out dependencies | 3/5 | Uniswap has meaningful trading and protocol revenue across several chains, but Ethereum mainnet still accounts for about half of both and hosts UNI governance. That earns credit for diversification, but not for independence from Ethereum. ([defillama.com](https://defillama.com/protocol/uniswap?fees=true&groupBy=cumulative)) |

Score 67/100 · PASS (needs ≥ 60 and no answer ≤ 1)

<details><summary>Sources</summary>

**Durable advantage**

- In the 30 days ended November 3, 2026, Allium ranked Uniswap first across 527 DEX venues at $83.9B in multichain volume (28% of the tracked total), versus $63.4B for PancakeSwap. ([allium.so](https://www.allium.so/blog/top-dex-by-volume/))
- On March 11, 2026, Uniswap Labs announced that MetaMask had added the Uniswap API as one of its swap providers, joining integrations including Ledger and OKX; MetaMask says it compares quotes across venues. ([blog.uniswap.org](https://blog.uniswap.org/metamask-integrates-uniswap-api-for-native-swaps))
- Since December 2025, collected protocol fees have been used to burn UNI, giving the token an economic link to protocol usage. ([developers.uniswap.org](https://developers.uniswap.org/docs/ecosystem/governance/uni?utm_source=openai))

**Real economics**

- On December 29, 2025, Uniswap executed UNIfication, routing protocol fees from enabled pools to UNI burns and separately burning 100 million UNI from the treasury. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-unification-proposal/25881/1?utm_source=openai))
- On July 18, 2026, Uniswap Labs reported that monthly protocol fees rose from about $3.1 million in February to $5.1 million in June, funding about 7.5 million UNI in cumulative recurring burns by July. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-temp-check-activate-v4-protocol-fees/26162?utm_source=openai))
- The growth budget is 20 million UNI per year from the existing treasury, not newly minted tokens. A July 16, 2026 onchain comparison showed about 1.1 million UNI burned per month versus about 1.67 million UNI per month in budgeted treasury outflows. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-temp-check-activate-v4-protocol-fees/26162?utm_source=openai))

**No leverage**

- Uniswap’s protocol documentation describes swaps against token reserves deposited by liquidity providers. ([developers.uniswap.org](https://developers.uniswap.org/docs/get-started/concepts/how-uniswap-works?utm_source=openai))
- UNIfication, approved December 26, 2025, established an annual growth and development budget of 20 million UNI, vesting quarterly from January 1, 2026. ([gov.uniswap.org](https://gov.uniswap.org/t/uniswap-foundation-summary-fy-2025-financials/26068))
- As of December 31, 2025, the Foundation reported $49.9 million in cash and stablecoins. Its pre-reorganization plan projected runway through January 2027 and earmarked UNI reserves for future funding needs. ([gov.uniswap.org](https://gov.uniswap.org/t/uniswap-foundation-summary-fy-2025-financials/26068))

**Aligned, honest stewards**

- December 2025: UNI governance approved UNIfication, activating fees on Ethereum v2 and selected v3 pools to fund ongoing UNI burns and executing a one-time burn of 100 million treasury UNI. ([gov.uniswap.org](https://gov.uniswap.org/t/executed-temp-check-protocol-fee-expansion-eight-more-chains-and-remaining-mainnet-v3-pools/26035?utm_source=openai))
- May 31, 2024: The Uniswap Foundation postponed the scheduled onchain vote on the proposed fee-reward mechanism on the day it was due, citing a concern from a stakeholder it did not name. ([gov.uniswap.org](https://gov.uniswap.org/t/temperature-check-activate-uniswap-protocol-governance/22936?page=6&utm_source=openai))
- July 12, 2021: The DeFi Education Fund sold 500,000 UNI, half its DAO grant, for about $10.2 million to fund operations. The sale drew public questions about notice and oversight; it was a grant recipient's sale, not a confirmed sale by Uniswap insiders. ([defieducationfund.org](https://www.defieducationfund.org/defi-education-fund-update/?utm_source=openai))
- September 4, 2024: Uniswap Labs agreed to a $175,000 CFTC penalty over leveraged retail commodity transactions. The order concerned derivatives compliance, not deception of UNI holders or misuse of governance. ([cftc.gov](https://www.cftc.gov/PressRoom/PressReleases/8961-24?utm_source=openai))

**Slow-changing core**

- November 2, 2018: Uniswap v1 launched on Ethereum, using automated liquidity pools to swap tokens against ETH. ([blog.uniswap.org](https://blog.uniswap.org/uniswap-history?utm_source=openai))
- May 2020: v2 added direct ERC-20 pairs. May 2021: v3 introduced concentrated liquidity. January 2025: v4 added customizable pool features through hooks. All three kept the automated market maker model. ([support.uniswap.org](https://support.uniswap.org/hc/en-us/articles/7425482965517-Uniswap-v2-v3-and-v4?utm_source=openai))
- September 2020: UNI launched as the protocol’s governance token. In December 2025, protocol fees began funding UNI burns, while UNI retained its governance role. ([blog.uniswap.org](https://blog.uniswap.org/uni?clid=00Q1I00000LtNYcUAN&utm_source=openai))

**Spread-out dependencies**

- DefiLlama’s late-November 2026 snapshot: Ethereum generated $3.97M of $8.29M in 30-day protocol revenue (48%); Base contributed $2.07M and Robinhood Chain $1.11M. The top three accounted for about 86%. ([defillama.com](https://defillama.com/protocol/uniswap?fees=true&groupBy=cumulative))
- DefiLlama tracked $64.1B in 30-day swap volume across Uniswap deployments: $32.5B on Ethereum, $13.3B on Robinhood Chain, $7.6B on Base and $3.9B on Arbitrum. ([defillama.com](https://defillama.com/protocol/uniswap?groupBy=daily&volume=true))
- Uniswap’s official documentation lists the UNI token, GovernorBravo and governance timelock contracts on Ethereum mainnet. ([developers.uniswap.org](https://developers.uniswap.org/docs/ecosystem/governance/uni))

</details>

_Answers by gpt-6.2-sol at 2026-11-30T05:27:00+00:00; lookups by gpt-6.2-sol at 2026-11-30T05:26:40+00:00._

## Charts

![price](charts/price.png)
![supply](charts/supply.png)
![holders](charts/holders.png)
![dex](charts/dex.png)

## Chat

**Me**

In two sentences: what would have to change for UNI to pass?

---

**Agent**

To clear the trend rule, UNI’s 12-month USD return would need to turn positive (it’s −24.1% in the current analysis) and its price would need to be above its 40-week moving average. The judges would also need evidence that UNI is necessary for Uniswap’s core product, not just useful for governance and fee burns; even then, the current screen excludes it until March 1, 2027.


---

Saved from the notebook. Not investment advice.

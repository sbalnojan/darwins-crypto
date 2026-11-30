# My crypto investing philosophy

My approach starts from Pulak Prasad's *What I Learned About Investing from Darwin*: a Darwinian selection process, combined with value-investing discipline.

Rather than looking for reasons to buy a token, I start with the widest possible universe and eliminate inferior opportunities until only a handful of high-quality candidates remain.

I am not trying to catch every token that goes up. I am trying to minimize the chance of buying a bad one.

**I would rather miss ten good opportunities than knowingly enter one bad one.**

## 1. Inspirations

**Pulak Prasad — *What I Learned About Investing from Darwin***

The foundation of the selection process.

- Avoid big risks.
- Buy high quality at a fair price.

First decide what I should never buy, before considering what I should buy.

Prasad stays away from new businesses and fast-changing industries, because he judges a business by its long history. Crypto is new and fast-changing by definition, so I can't copy that rule. Instead I tighten it: a token only gets a look if there is a clear, long-term basis behind it: a foundational idea that will still matter in ten years, accountable people, and an organisation built to last.

**Howard Marks — *The Most Important Thing***

The foundation of the risk philosophy.

- Prioritize risk over potential returns.
- Risk is the chance of a permanent loss, not volatility. Prices that swing a lot are not a risk in themselves; a token going to zero is.
- Understand price in relation to value. A high-quality token can still be a bad purchase if I pay too much.
- Be patient and highly selective, and accept missed opportunities.
- Understand market cycles.

I don't need to be invested all the time to be a successful investor.

| Inspiration | Role in the system |
| --- | --- |
| Darwin, via Prasad | Selection through elimination |
| Pulak Prasad | Exclusion, long-term foundation and quality |
| Howard Marks | Risk, price versus value, and discipline |

## 2. The filtering architecture

Every level exists to eliminate tokens, not to manufacture reasons to buy. No token is entitled to reach the next level. The exact rules and thresholds are in [`rules.md`](rules.md).

### Level 0 — The universe

One token at a time, judged in USD. The numbers come from on-chain data: price history, supply, holders, issuance, liquidity. Facts that aren't on-chain (upcoming unlocks, who can change the contract, hacks) are looked up on the web by an LLM, one fact per call, with sources. The judgment calls that numbers can't settle (is there a lasting idea, who is behind it, is it a quality business) come from LLM judges with a fixed rubric, one call per question.

### Level 1 — Zero-tolerance exclusions

The most important level, and the one most directly from Prasad: before asking whether a token is attractive, ask whether it is unacceptable. Nine exclusions:

1. **Exit risk.** Someone can freeze, pause or blacklist the token, or it has been hacked recently.
2. **No turnarounds.** A token in a structural downtrend is out.
3. **Dilution overhang.** Large unlocks are coming, or the treasury is selling.
4. **Erratic supply policy.** Unscheduled mints or burns, or an issuance schedule that keeps changing.
5. **Overheated.** Price far above what holders paid for it.
6. **Pegs and control.** Stablecoins and wrapped tokens; tokens controlled by an admin key or a handful of wallets.
7. **Net dilution.** Holding a token pays nothing by default. If new issuance outpaces what flows back to holders (fees, buybacks, burns), simply holding it costs me.
8. **Insufficient liquidity.** Too little real trading to get in and out.
9. **No long-term foundation.** No clear foundational idea, no accountable people, or no organisation built to last. Three LLM judges, one for each; any of them saying no is enough.

Failing one is deliberately severe:

- Automatic exclusion.
- No consideration for at least 13 weeks.
- The clock restarts if the condition comes back.
- Missing or ambiguous data means skip. A judge that can't tell counts as missing.

A great score elsewhere never makes up for a failed exclusion.

**A bad opportunity with good characteristics is still an unacceptable opportunity.**

### Level 2 — Quality

Once I've eliminated everything I don't want to own, I look for what I do want to own: quality the way Prasad means it, robust at every level. Six LLM judges score a token 0 to 5, each on one question:

1. **Durable advantage.** Something competitors can't easily copy: network effects, liquidity, integrations.
2. **Real economics.** Real money from real users, not token emissions. The token version of a high return on capital.
3. **No leverage.** No reliance on borrowing or token sales to survive. Prasad detests debt.
4. **Aligned, honest stewards.** No history of misleading users or turning governance against holders.
5. **Slow-changing core.** The same core purpose for years, not a pivot with every narrative.
6. **Spread-out dependencies.** No single partner, chain, whale or subsidy holding it up.

The six scores add up to one quality score out of 100. A token needs 60 or more, and no single criterion at 1 or below: one weak link is enough to say no.

### Level 3 — High quality at a fair price

Where Marks and Prasad meet. A high-quality token is not automatically a good purchase; the price still matters. Valuation is a guardrail, not a buy signal: I won't buy a token because it's cheap, and I won't buy one that is far too expensive because it's good. In practice that's exclusion 5.

The sweet spot: a token with a long-term foundation, high quality at every level, no net dilution and a reasonable price.

### Level 4 — Ranking (optional)

Only tokens that pass every earlier level get ranked, against the others I've analyzed: highest quality first, with a penalty for paying far above what holders paid. If only one qualifies, that's one. If none qualify, I buy nothing.

## 3. How I decide

At every stage, the burden of proof is on the token.

I never lower my standards just because I haven't bought anything in a while.

## 4. Ten commandments

1. Avoid big risks before pursuing big returns.
2. Eliminate before selecting.
3. Never speculate on turnarounds.
4. No long-term foundation, no investment.
5. Judge what a token has shown, not what it promises.
6. Demand quality at every level; one weak link is enough to say no.
7. Never knowingly overpay for quality.
8. Err on the side of omission rather than commission.
9. Never deviate from the predetermined rules.
10. Accept inactivity as a legitimate investment decision.

## 5. In one statement

> I don't try to predict crypto markets. I try to find a small number of exceptionally good tokens by systematically eliminating inferior ones.
>
> I avoid permanent losses, insist on a long-term foundation and quality at every level, refuse to overpay, and keep strict discipline.
>
> I accept missed opportunities as the cost of selectivity. I have no obligation to buy, no obligation to be invested, and no obligation to take part in every rally.
>
> My default is inactivity. A token has to earn its place.

Ultimately this is a system for deciding what not to buy, with the occasional purchase as a by-product. That's what makes it Darwinian.

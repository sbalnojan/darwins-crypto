> My investing philosophy, written for FX. The crypto version of the rules is in rules.md.

# **Your FX trading philosophy & filtering system**

Your approach is essentially **a Darwinian selection process applied to currency markets, combined with value-investing principles, strict risk management and trend following.**

Rather than actively looking for reasons to buy a currency pair, you start with the widest possible universe and systematically eliminate inferior opportunities until only a handful of high-quality candidates remain.

You are not trying to capture every profitable trade. You are trying to minimize the probability of entering a bad one.

**You would rather miss ten good opportunities than deliberately enter one bad opportunity.**

# **1. Your intellectual inspirations**

**Pulak Prasad — What I Learned About Investing from Darwin**

The foundation of your selection process.

- Avoid big risks.
- Buy high quality at a fair price.
- Be very lazy.

You first identify what you should never buy, before considering what you should buy.

**Howard Marks — The Most Important Thing**

The foundation of your risk philosophy.

- Prioritize risk over potential returns.
- Understand price in relation to value.
- Be patient and highly selective.
- Accept missed opportunities.
- Understand market cycles.

You do not need to be continuously invested to be a successful investor.

**Paul Tudor Jones — Trend Following**

The foundation of your directional trading philosophy.

Your interpretation of his approach is remarkably simple: something that is going up is more likely to continue going up than you are willing to bet on a reversal.

Buy demonstrated strength rather than anticipated strength.

Together, these three philosophies form the basis of your system:

| Inspiration      | Role in your system             |
| ---------------- | ------------------------------- |
| Darwin           | Selection through elimination   |
| Pulak Prasad     | Quality, exclusion and patience |
| Howard Marks     | Risk, valuation and discipline  |
| Paul Tudor Jones | Momentum and trend continuation |

# **2. Your complete filtering architecture**

Conceptual illustration — every successive filter reduces the number of eligible opportunities.

Every level is designed to eliminate opportunities, not manufacture reasons to trade. No currency pair is entitled to progress to the next level.

## **Level 0 — The universe**

Start with the broadest practical universe of liquid, tradable currency pairs.

Your original system includes G10 currencies and selected liquid emerging-market currencies such as MXN, BRL and ZAR.

The starting data includes price history, momentum, interest-rate differentials, purchasing power parity, sovereign risk, monetary policy, volatility and liquidity.

Your intended holding horizon is approximately **three months**, with weekly decision-making rather than daily speculation.

## **Level 1 — Zero-tolerance exclusion filter**

This is arguably the most important part of your entire system and the part most directly inspired by Pulak Prasad.

Before determining whether something is attractive, determine whether it is unacceptable.

Your existing Level 1 document defines eight automatic disqualifiers.

**1. Capital controls and sanctions**

Reject currencies subject to relevant sanctions, extensive capital controls or newly tightened restrictions.

**2. Structural downtrends**

Reject turnaround opportunities where the 12-month return is zero or negative, or price is below its 40-week moving average.

**3. Excessive sovereign debt and financial stress**

Reject when public debt exceeds 90% of GDP and is rising, or five-year sovereign CDS spreads are in the highest quartile of the G20 comparison set.

**4. Erratic monetary policy**

Reject three or more policy-rate changes or two or more ad hoc FX interventions within six months, or realized weekly volatility exceeding twice its one-year median.

**5. Excessive valuation**

Reject currencies estimated to be more than 15% overvalued according to PPP or BEER valuation models.

**6. Governance and currency peg risks**

Reject pegged or heavily managed currencies, or those with a central-bank independence score below 0.4 on the specified index.

**7. Unfavorable carry**

Reject annualized negative carry exceeding 0.25% when momentum is only marginally positive.

**8. Insufficient liquidity**

Reject excessive bid-ask spreads above 20 pips for majors or 40 pips for liquid emerging-market pairs, or daily turnover below 1% of global FX volume.

The consequences of failing any one of these filters are deliberately severe:

- Automatic disqualification.
- No consideration for at least 13 weeks.
- Restart the exclusion period if the condition reappears.
- Missing or ambiguous data means skipping the opportunity.

There is no compensating for a failed exclusion filter with an exceptionally attractive score elsewhere.

**A bad opportunity with good characteristics is still an unacceptable opportunity.**

## **Level 2 — Identify high-quality opportunities**

Once you have eliminated everything you do not want to own, you start identifying what you actually want to own.

In your system, quality is defined primarily through observable behavior rather than economic predictions.

| Quality criterion        | Requirement                                |
| ------------------------ | ------------------------------------------ |
| Structural trend         | Positive 12-month trend                    |
| Long-term price strength | Above 40-week moving average               |
| Intermediate momentum    | Positive 13-week return                    |
| Intermediate trend       | Above 13-week SMA                          |
| Carry                    | At least +0.5 percentage points annualized |
| Monetary stability       | Passes Level 1                             |
| Sovereign stability      | Passes Level 1                             |
| Liquidity                | Passes Level 1                             |

The combination of structural and intermediate trend requirements is a conservative interpretation of your two existing rule sets.

You want to buy currencies that are already demonstrating strength, against currencies that are relatively weaker, while benefiting from supportive interest-rate differentials.

You are not interested in predicting bottoms, identifying turnarounds or betting against the prevailing trend.

## **Level 3 — High quality at a fair price**

This is where Howard Marks and Pulak Prasad intersect.

A strong currency is not automatically a good purchase. The price you pay still matters.

Your valuation framework uses:

- **PPP:** Purchasing Power Parity.
- **BEER:** Behavioral Equilibrium Exchange Rate.
- Relative valuation between the two currencies.
- An upper limit on acceptable overvaluation.

Valuation is a guardrail, not a buy signal.

You will not buy a currency simply because it is cheap. Equally, you will not buy an excessively expensive currency simply because it is strong.

### **Your ideal opportunity**

The sweet spot is a fundamentally acceptable currency, with demonstrated upward momentum, positive carry and reasonable valuation.

## **Level 4 — Rank the surviving opportunities**

Only after passing the preceding filters does a currency pair deserve to be scored.

Your updated three-month system uses the following formula:

### **Opportunity score**

\\[ \begin{aligned} S={}&0.50R\_{13w}\\\ &+0.25R\_{26w}\\\ &+0.25R\_{52w}\\\ &+0.30R\_{\text{carry}}\\\ &-0.20R\_{|\text{PPP}|} \end{aligned} \\]

13-week momentum rank

+0.50

26-week momentum rank

+0.25

52-week momentum rank

+0.25

Carry rank

+0.30

Absolute PPP misvaluation penalty

-0.20

Coefficients from your v1.1 draft, not normalized percentage weights.

Shorter-term momentum receives the greatest individual weight because your intended holding period is approximately three months. Longer-term momentum provides additional context.

Carry improves the score, while absolute valuation deviations reduce it.

You then select only the highest-ranking five to eight opportunities at most. If only one qualifies, you buy one. If none qualify, you buy nothing.

# **3. Execution and risk management**

Even a high-quality opportunity at a fair price can result in a loss. Therefore, selection alone is not enough.

Your execution framework is intended to be entirely mechanical.

| Rule                             | Current system                                     |
| -------------------------------- | -------------------------------------------------- |
| Review frequency                 | Every Friday after New York close                  |
| Target holding period            | Approximately 13 weeks                             |
| Entry                            | Next qualifying weekly close or 1× ATR pullback    |
| Risk per trade                   | 0.5–1% of equity                                   |
| Initial stop-loss                | 3× ATR(20)                                         |
| Trailing stop                    | 3× ATR once profitable                             |
| Portfolio volatility target      | Approximately 10% annualized                       |
| Maximum concurrent positions     | 5–8                                                |
| Maximum single-currency exposure | 40%                                                |
| Crash protection                 | Reduce or exit exposure during abnormal volatility |
| Discretionary overrides          | None                                               |

The objective is to protect yourself against individual errors, excessive leverage, correlated positions and adverse market developments.

## **Exit rules**

Any one of the following is sufficient to trigger an exit under your updated system:

- Weekly close below the 13-week moving average.
- 13-week momentum becomes zero or negative.
- Trailing stop is triggered.
- Carry turns negative.
- PPP overvaluation exceeds 25%.
- After 13 weeks, the position no longer qualifies upon reassessment.

You do not remain invested because you believe the market will eventually prove you right.

# **4. Your weekly decision-making process**

At every stage, the burden of proof is on the opportunity.

You never lower your standards simply because you haven't traded in a while.

# **5. The fundamental principles of your system**

I would distill your entire philosophy into ten permanent commandments:

01

Avoid big risks before pursuing big returns.

02

Eliminate before selecting.

03

Never speculate on turnarounds.

04

Buy demonstrated strength, not predicted strength.

05

Never knowingly overpay for quality.

06

Prefer multiple supporting characteristics over a single attractive signal.

07

Err on the side of omission rather than commission.

08

Never force a trade.

09

Never deviate from predetermined risk rules.

10

Accept inactivity as a legitimate investment decision.

# **6. What remains unresolved**

Your philosophy is already well defined. However, the current technical system is still a draft, and there are several points to resolve before making the rules permanent.

| Component       | Inconsistency or limitation                                                                                 |
| --------------- | ----------------------------------------------------------------------------------------------------------- |
| Trend           | Level 1 uses 12 months and 40 weeks; v1.1 uses 13 weeks. I have interpreted these as complementary filters. |
| Valuation       | Level 1 excludes overvaluation above 15%; v1.1 uses 20%.                                                    |
| Scoring         | Rank definitions and coefficients need standardization.                                                     |
| Liquidity       | The 1% global turnover threshold may be excessively restrictive.                                            |
| Monetary policy | Frequent rate changes do not necessarily indicate poor monetary management.                                 |
| Sovereign debt  | High debt alone is not necessarily indicative of currency weakness.                                         |
| Validation      | The complete system has not yet been demonstrated to work through backtesting in the supplied documents.    |

I have organized your existing documents into numbered filtering levels for clarity, rather than introducing a fundamentally different strategy.

These distinctions matter because a filter should eliminate opportunities for an empirically defensible reason, not simply because it sounds sensible. Otherwise, excessive filtering could inadvertently eliminate the very opportunities you seek.

# **7. Your philosophy in one statement**

If I were to write the founding investment philosophy for your FX system, it would be:

> We do not seek to predict currency markets. We seek to identify a small number of exceptionally attractive opportunities through the systematic elimination of inferior ones.
>
> We avoid unacceptable risks, purchase demonstrated strength at reasonable valuations, require supportive economic and market characteristics, and maintain strict discipline in execution and risk management.
>
> We accept missed opportunities as the necessary cost of selectivity. We have no obligation to trade, no obligation to be invested, and no obligation to participate in every profitable market movement.
>
> Our default position is inactivity. An opportunity must earn its place in our portfolio.

Ultimately, **you are building a system for deciding what not to buy, with the occasional purchase being a by-product of that process.**

That is what makes your approach particularly Darwinian.

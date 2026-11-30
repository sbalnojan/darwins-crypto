# Crypto investing like Darwin

I'm trying a crypto version of my investing philosophy, based loosely on the investment philosophies of Pulak Prasad & Howard Marks: first rule out everything I shouldn't own, then judge what's left on quality and price. This repo is a marimo notebook that does that for one token at a time. The numbers come from Dune; the judgment calls come from LLM judges with a fixed rubric. The notebook ends in a chat with an agent that knows the philosophy and the numbers, and can run more analytics queries (via Dune.com).

A screening tool for my own judgment, not investment advice.

![The notebook on UNI: token card, onchain charts, the nine exclusions, quality, and the chat running its own Dune query](docs/img/demo.gif)

<sub>UNI on Ethereum, 30 Nov 2026. Excluded until 1 March 2027: down 24% over twelve months, and you don't need UNI to use Uniswap.</sub>

## How it works

1. **Pick a token**, or fetch a new one from Dune by chain and contract address.
2. **Level 1:** nine exclusions. Numbers from Dune; facts that aren't onchain (unlocks, admin keys, hacks…) from web lookups by an LLM; a long-term foundation check by three LLM judges. Each row gets a plain sentence saying what it means for this token. One fail excludes the token for 13 weeks. (Fair window IMHO, until then, the fundamentals of the exclusion criteria don't really change)
3. **Level 2:** quality the Prasad way: six LLM judges, one question each, assembled into a score out of 100.
4. **Level 3:** fair price; that's exclusion 5.
5. **Verdict:** eligible, excluded until a date, skipped (missing data), or not eligible.
6. **Charts:** price with its 40-week average, supply, holders, DEX volume.
7. **Agent:** "Let's talk about it" at the bottom; reads the cached tables and the answers, and runs Dune queries.
8. **Save:** my notes plus the whole analysis (verdict, checks with sources, answers, charts, Dune tables, chat) go to `analyses/` as a pull request, so the due-diligence log is reviewed and kept in git.

Rules: [`docs/rules.md`](docs/rules.md). Philosophy: [`docs/philosophy.md`](docs/philosophy.md).

## What it looks like

**The verdict first.** One tile per exclusion, plus quality. Amber means it failed.

![Token card for UNI](docs/img/card.png)

**The onchain picture,** straight from Dune: price against its 40-week average, supply after mints and burns, the biggest holders (exchanges and contracts don't count toward the top-10 share), and DEX volume.

![Charts for UNI](docs/img/charts.png)

**Every exclusion in one sentence.** The LLM writes what the rule means for this token from the numbers underneath. Facts that aren't onchain show where they came from.

![The exclusions table](docs/img/exclusions.png)

**Then ask.** The agent reads the cached tables and writes its own Dune queries when it needs more. Here it checked whether UNI's biggest wallets are selling.

![The agent answering with a Dune query](docs/img/chat.png)

## Run it

Open the repo in GitHub Codespaces. It needs two keys, both set as [Codespaces secrets](https://github.com/settings/codespaces) with access to this repo:

- **`DUNE_API_KEY`**: the notebook needs somewhere to pull onchain analytics from, and I've chosen [Dune](https://dune.com). Create an API key in your Dune team settings (the API needs a paid plan or Dune's trial).
- **`OPENAI_API_KEY`**: for the LLM judges and the agent at the bottom of the notebook.

Codespaces reads secrets when it starts, so restart the Codespace after adding one. Then:

```
marimo run notebooks/darwin.py     # use it as an app
marimo edit notebooks/darwin.py    # change it
```

Without a Dune key the notebook runs on three **fictional sample tokens** in `data/samples/`, with fictional lookups, answers and sentences, one for each path through the rules: AMMX (eligible), NEWT (excluded) and SLOWX (not eligible: a weak link in its economics).

Tests: `pytest`.

**What one run costs.** Fetching a token: six Dune queries, about 52 credits for UNI, paid once per token because the results are cached ([why](docs/rules.md#cost)). The LLM pass: 20 calls to `gpt-6.2-sol` with web search (10 fact lookups, 9 judges, 1 for the sentences). The chat: one or more calls per message; the agent's own Dune queries stop at 50 credits per chat.

## Talk it through in Claude Desktop

1. **Repo as context.** Make a project in Claude. In its project knowledge, click **+** → **GitHub**, pick this repo, and select `docs/`, `analyses/` and this README. After merging a new analysis, click **Sync**.
2. **Dune.** Go to **Customize → Connectors → Add custom connector**. Name it `Dune`, URL `https://api.dune.com/mcp/v1` (no trailing slash). Click **Connect**, sign in to Dune and pick the team. Queries use that team's credits.
3. **Ask.** For example: "Read the latest UNI analysis. Have the top holders kept sending UNI to exchanges since then? Check on Dune."

The GitHub integration only reads files on a branch, so an analysis shows up once its PR is merged.

## Layout

```
notebooks/darwin.py        the notebook
crypto_filter/rules.py     the rules from docs/rules.md, as code
crypto_filter/judges.py    the LLM judges: one call per criterion, cached as judgments.json
crypto_filter/lookups.py   web lookups for facts that aren't onchain, cached as lookups.json
crypto_filter/explain.py   one plain sentence per exclusion, cached as explanations.json
crypto_filter/agent.py     the chat agent and its tools
crypto_filter/record.py    saves an analysis to analyses/ and opens the pull request
crypto_filter/dune.py      runs queries/ against Dune, caches results, logs credits
queries/*.sql              one DuneSQL query per table the rules use
analyses/                  the due-diligence log: one folder per saved analysis
data/samples/              fictional sample tokens
data/cache/                tokens fetched from Dune (one folder each, with overrides.json for facts filled in by hand)
data/exclusions.csv        tokens currently excluded, and until when
data/credits.csv           Dune credits used per query
```

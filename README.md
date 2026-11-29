# darwins-crypto

One token in, one verdict out.

A marimo notebook that judges a single crypto token with my investing philosophy: eliminate first, then buy demonstrated strength at a fair price (Pulak Prasad's *What I Learned About Investing from Darwin*, Howard Marks, Paul Tudor Jones). Every number comes from Dune. The notebook ends in a chat with an agent that knows the philosophy and the numbers, and can run more Dune queries.

A screening tool for my own judgment, not investment advice.

## How it works

1. **Pick a token**, or fetch a new one from Dune by chain and contract address.
2. **Level 1:** eight exclusions. One fail excludes the token for 13 weeks.
3. **Levels 2–3:** four trend checks; the fair-price guardrail is exclusion #5.
4. **Verdict:** eligible, excluded until a date, skipped (missing data), or not eligible.
5. **Charts:** price with 13- and 40-week averages, supply, holders, DEX volume.
6. **My call:** a probability for eligible tokens, saved to `data/calls.csv`.
7. **Agent:** asks and answers about this token; reads the cached tables and runs Dune queries.

Rules: [`docs/rules.md`](docs/rules.md). Philosophy: [`docs/philosophy.md`](docs/philosophy.md).

## Run it

Open the repo in GitHub Codespaces. Add `OPENAI_API_KEY` and, when you have one, `DUNE_API_KEY` as Codespaces secrets. Then:

```
marimo run notebooks/darwin.py     # use it as an app
marimo edit notebooks/darwin.py    # change it
```

Without a Dune key the notebook runs on three **fictional sample tokens** in `data/samples/`, one for each path through the rules: AMMX (eligible), NEWT (excluded) and SLOWX (not eligible).

Tests: `pytest`.

## Layout

```
notebooks/darwin.py        the notebook
crypto_filter/rules.py     the rules from docs/rules.md, as code
crypto_filter/agent.py     the chat agent and its tools
crypto_filter/dune.py      runs queries/ against Dune, caches results, logs credits
queries/*.sql              one DuneSQL query per table the rules use
data/samples/              fictional sample tokens
data/cache/                tokens fetched from Dune (one folder each, with overrides.json for facts filled in by hand)
data/calls.csv             my probability calls
data/exclusions.csv        tokens currently excluded, and until when
data/credits.csv           Dune credits used per query
```

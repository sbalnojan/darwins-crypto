# darwins-crypto

One token in, one verdict out.

A marimo notebook that judges a single crypto token with my investing philosophy: eliminate first, then buy demonstrated strength at a fair price (based loosely on the investment philosophies of Pulak Prasad & Howard Marks). The notebook ends in a chat with an agent that knows the philosophy and the numbers, and can run more analytics queries (via Dune.com).

A screening tool for my own judgment, not investment advice.

## How it works

1. Enter a token and chain.
2. Saved DuneSQL queries fetch their data (cached, so reruns cost no credits).
3. Level 1: eight exclusions. One failure excludes it for 13 weeks. (Fair window IMHO, until then, the fundamentals of the exclusion criteria don't really change)
4. Levels 2–3: trend and fair-price checks.
5. Verdict: eligible, excluded until a date, or skipped.
6. Charts.
7. My own probability call, saved to `calls.csv`.
8. Agent chat.

Rules: [`docs/rules.md`](docs/rules.md). Philosophy: [`docs/philosophy.md`](docs/philosophy.md).

## Run it

Open the repo in GitHub Codespaces. It needs two keys, both set as [Codespaces secrets](https://github.com/settings/codespaces) with access to this repo:

- **`DUNE_API_KEY`**: the notebook needs somewhere to pull on-chain analytics from, and I've chosen [Dune](https://dune.com). Create an API key in your Dune team settings (the API needs a paid plan or Dune's trial).
- **`OPENAI_API_KEY`**: for the agent at the bottom of the notebook.

Codespaces reads secrets when it starts, so restart the Codespace after adding one. Then:

```
marimo edit notebooks/crypto_filter.py
```

## Status

Scaffold only. The notebook comes next.

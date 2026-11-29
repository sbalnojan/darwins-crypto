# darwins-crypto

One token in, one verdict out.

A marimo notebook that judges a single crypto token with my investing philosophy: eliminate first, then buy demonstrated strength at a fair price (Darwin via Pulak Prasad, Howard Marks, Paul Tudor Jones). Every number comes from Dune. The notebook ends in a chat with an agent that knows the philosophy and the numbers, and can run more Dune queries.

A screening tool for my own judgment, not investment advice.

## How it works

1. Enter a token and chain.
2. Saved DuneSQL queries fetch its data (cached, so reruns cost no credits).
3. Level 1: eight exclusions. One fail excludes it for 13 weeks.
4. Levels 2–3: trend and fair-price checks.
5. Verdict: eligible, excluded until a date, or skipped.
6. Charts.
7. My own probability call, saved to `calls.csv`.
8. Agent chat.

Rules: [`docs/rules.md`](docs/rules.md). Philosophy: [`docs/philosophy.md`](docs/philosophy.md).

## Run it

Open in GitHub Codespaces. Set `DUNE_API_KEY` and `ANTHROPIC_API_KEY` as Codespaces secrets, then:

```
marimo edit notebooks/crypto_filter.py
```

## Status

Scaffold only. The notebook comes next.

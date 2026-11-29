"""Writes three fictional sample tokens to data/samples/. Run: python -m crypto_filter.sample

The numbers are invented. They have the same shape as the Dune query results, so the
notebook works without a Dune key, and each one takes a different path through the rules.
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from .config import SAMPLES

TODAY = date(2026, 11, 23)  # a Monday, so weekly rows line up with Dune's date_trunc('week')


def _weeks(n: int) -> list[str]:
    return [(TODAY - timedelta(weeks=n - 1 - i)).isoformat() for i in range(n)]


def _path(points: list[tuple[int, float]], n: int, noise: float, rng: random.Random) -> list[float]:
    """Piecewise-linear price path through (week, price) points, with multiplicative noise."""
    out = []
    for w in range(n):
        for (w0, p0), (w1, p1) in zip(points, points[1:]):
            if w0 <= w <= w1:
                base = p0 + (p1 - p0) * (w - w0) / max(w1 - w0, 1)
                break
        out.append(round(base * (1 + rng.gauss(0, noise)), 4))
    out[-1] = points[-1][1]
    return out


def _supply(n: int, start: float, weekly_rate: float, jumps: dict[int, float]) -> pd.DataFrame:
    rows, s = [], start
    for i, wk in enumerate(_weeks(n)):
        minted = s * weekly_rate + s * jumps.get(i, 0.0)
        s += minted
        rows.append({"week": wk, "minted": round(minted, 2), "burned": 0.0, "supply": round(s, 2)})
    return pd.DataFrame(rows)


def _dex(prices: list[float], daily_usd: float, discount: float, traders: int, rng: random.Random) -> tuple[pd.DataFrame, pd.DataFrame]:
    weekly = []
    for wk, p in zip(_weeks(len(prices)), prices):
        vol = daily_usd * 7 * rng.uniform(0.8, 1.2)
        weekly.append({"week": wk, "volume_usd": round(vol), "token_amount": round(vol / (p * (1 - discount)), 2),
                       "unique_traders": int(traders * 7 * 0.6 * rng.uniform(0.85, 1.15))})
    daily = [{"day": (TODAY - timedelta(days=29 - i)).isoformat(), "volume_usd": round(daily_usd * rng.uniform(0.8, 1.2)),
              "unique_traders": int(traders * rng.uniform(0.85, 1.15))} for i in range(30)]
    return pd.DataFrame(weekly), pd.DataFrame(daily)


def _holders(named: list[tuple[str, float, str | None, bool, bool]], tail: list[float]) -> pd.DataFrame:
    rows = [{"address": a, "share": s, "exchange": ex, "is_contract": c, "treasury": t} for a, s, ex, c, t in named]
    rows += [{"address": f"0x{i:040x}", "share": s, "exchange": None, "is_contract": False, "treasury": False}
             for i, s in enumerate(tail, start=1)]
    return pd.DataFrame(rows)


def _judgments(foundation: dict[str, tuple[str, str]], quality: dict[str, tuple[int | None, str]]) -> dict:
    """Fictional judge results in the same shape judges.run() writes."""
    from .judges import FOUNDATION, QUALITY
    f = [{"id": c["id"], "name": c["name"], "verdict": foundation[c["id"]][0], "reason": foundation[c["id"]][1],
          "evidence": ["fictional sample"], "confidence": "medium"} for c in FOUNDATION]
    q = [{"id": c["id"], "name": c["name"], "score": quality[c["id"]][0], "reason": quality[c["id"]][1],
          "evidence": ["fictional sample"], "confidence": "medium"} for c in QUALITY]
    return {"model": "fictional sample", "web_search": False, "at": "2026-11-29T00:00:00+00:00", "foundation": f, "quality": q}


def _write(sym: str, meta: dict, overrides: dict, tables: dict[str, pd.DataFrame], judgments: dict) -> None:
    d = SAMPLES / sym
    d.mkdir(parents=True, exist_ok=True)
    (d / "judgments.json").write_text(json.dumps(judgments, indent=2) + "\n")
    (d / "meta.json").write_text(json.dumps({"symbol": sym, "sample": True, **meta}, indent=2) + "\n")
    (d / "overrides.json").write_text(json.dumps(overrides, indent=2) + "\n")
    for name, df in tables.items():
        df.to_csv(d / f"{name}.csv", index=False)


def main() -> None:
    rng = random.Random(7)
    empty_events = pd.DataFrame(columns=["event", "n"])

    # AMMX: a 3-year-old DEX governance token. Passes everything v1 can check.
    n = 70
    p = _path([(0, 5.1), (18, 5.8), (30, 5.6), (57, 7.7), (70, 8.2)], n, 0.03, rng)
    wk, dd = _dex(p, 14_200_000, 0.20, 2400, rng)
    _write("AMMX", {"name": "Fictional DEX governance token", "chain": "ethereum", "address": "0xa11ce00000000000000000000000000000000001"},
           {"control": "timelock", "timelock_hours": 48, "is_stablecoin": False, "is_wrapped": False},
           {"price_weekly": pd.DataFrame({"week": _weeks(n), "price_usd": p}),
            "supply_weekly": _supply(n, 98_000_000, 0.021 / 52, {}),
            "dex_weekly": wk, "dex_daily_30d": dd,
            "holders_top": _holders([("0xtreasury", 0.098, None, True, True), ("0xexchange", 0.061, "Big Exchange", False, False),
                                     ("0xvesting", 0.030, None, True, False)],
                                    [0.024, 0.019, 0.018, 0.016, 0.015, 0.013, 0.012, 0.011, 0.010, 0.009, 0.008]),
            "contract_events": empty_events},
           _judgments({"idea": ("pass", "A DEX: swapping tokens is a lasting need, and the token governs fees."),
                       "people": ("pass", "Named founders who have run the protocol since launch."),
                       "organisation": ("pass", "A foundation with several years of runway in stablecoins.")},
                      {"advantage": (4, "Deepest liquidity on its chain; integrations make it hard to replace."),
                       "economics": (4, "Steady swap fees from real users, well above emissions."),
                       "no_debt": (4, "No borrowing; treasury mostly in stablecoins."),
                       "stewards": (3, "No red flags, but a short record of governance votes."),
                       "slow_change": (3, "Same core product, two major version upgrades."),
                       "spread": (4, "Volume spread across many pairs and aggregators.")}))

    # NEWT: a 5-month-old launch, up 300%. Excluded.
    n = 21
    p = _path([(0, 0.25), (8, 0.40), (14, 0.70), (21, 1.0)], n, 0.06, rng)
    wk, dd = _dex(p, 3_100_000, 0.45, 1400, rng)
    _write("NEWT", {"name": "Fictional new launch", "chain": "base", "address": "0xb0b0000000000000000000000000000000000002"},
           {"control": "unprotected", "unlocks_next_13w": 0.35, "is_stablecoin": False, "is_wrapped": False},
           {"price_weekly": pd.DataFrame({"week": _weeks(n), "price_usd": p}),
            "supply_weekly": _supply(n, 400_000_000, 0.0, {6: 0.09, 14: 0.08}),
            "dex_weekly": wk, "dex_daily_30d": dd,
            "holders_top": _holders([("0xexchange", 0.05, "Big Exchange", False, False)],
                                    [0.14, 0.11, 0.08, 0.06, 0.05, 0.05, 0.04, 0.03, 0.03, 0.02]),
            "contract_events": empty_events},
           _judgments({"idea": ("fail", "A narrative token: no product needs it."),
                       "people": ("unknown", "Anonymous team, no record either way."),
                       "organisation": ("fail", "No organisation; funded by its own token sales.")},
                      {"advantage": (0, "Nothing a copy couldn't replace."), "economics": (0, "No revenue."),
                       "no_debt": (2, "No borrowing, but the treasury is its own token."),
                       "stewards": (1, "Insiders sold into the rally."), "slow_change": (None, "Too new to tell."),
                       "spread": (1, "One market maker provides most liquidity.")}))

    # SLOWX: an older lending token. Nothing rules it out, but its economics are a weak link.
    n = 70
    p = _path([(0, 3.0), (60, 4.5), (65, 5.4), (70, 4.7)], n, 0.025, rng)
    wk, dd = _dex(p, 2_500_000, 0.10, 900, rng)
    _write("SLOWX", {"name": "Fictional lending token", "chain": "ethereum", "address": "0xc0de000000000000000000000000000000000003"},
           {"control": "none", "is_stablecoin": False, "is_wrapped": False},
           {"price_weekly": pd.DataFrame({"week": _weeks(n), "price_usd": p}),
            "supply_weekly": _supply(n, 50_000_000, 0.0, {}),
            "dex_weekly": wk, "dex_daily_30d": dd,
            "holders_top": _holders([("0xexchange", 0.08, "Big Exchange", False, False)],
                                    [0.05, 0.04, 0.035, 0.03, 0.03, 0.025, 0.025, 0.02, 0.02, 0.015]),
            "contract_events": empty_events},
           _judgments({"idea": ("pass", "Lending is a lasting need, and the token governs risk parameters."),
                       "people": ("pass", "A known team with years of shipping."),
                       "organisation": ("pass", "A small company with a few years of runway.")},
                      {"advantage": (2, "Several near-identical lending markets compete for the same deposits."),
                       "economics": (1, "Most yield comes from token incentives, not interest paid by borrowers."),
                       "no_debt": (3, "No protocol debt, but depositors are partly recursive borrowers."),
                       "stewards": (3, "No red flags."), "slow_change": (4, "Same lending product for years."),
                       "spread": (2, "Two large depositors supply much of the liquidity.")}))


if __name__ == "__main__":
    main()

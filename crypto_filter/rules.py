"""The rules from docs/rules.md as code. No judgment calls live here, only thresholds."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date, timedelta
from statistics import mean

import pandas as pd

from .config import EXCLUSION_WEEKS, T
from .data import TokenData
from .judges import FOUNDATION, quality_score

PASS, FAIL, MISSING, NOT_IN_V1 = "PASS", "FAIL", "MISSING", "NOT IN V1"

ELIGIBLE = "ELIGIBLE"
EXCLUDED = "EXCLUDED"
SKIPPED = "SKIPPED"
NOT_ELIGIBLE = "NOT ELIGIBLE"


@dataclass
class Check:
    id: str
    name: str
    status: str
    value: str
    threshold: str
    notes: list[str] = field(default_factory=list)


@dataclass
class Result:
    symbol: str
    as_of: str
    checks: list[Check]
    quality: list[Check]
    verdict: str
    until: str | None
    reasons: list[str]
    facts: dict

    def to_dict(self) -> dict:
        return asdict(self)


def _pct(x: float) -> str:
    return f"{x * 100:+.1f}%"


def _share(x: float) -> str:
    return f"{x * 100:.1f}%"


def _usd(x: float) -> str:
    if x >= 1e9:
        return f"${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"${x / 1e6:.1f}M"
    if x >= 1e3:
        return f"${x / 1e3:.0f}k"
    return f"${x:,.2f}"


def _prices(td: TokenData) -> list[float]:
    df = td.table("price_weekly")
    if df is None or df.empty:
        return []
    return [float(p) for p in df.sort_values("week")["price_usd"].dropna()]


BURN_ADDRESSES = {"0x0000000000000000000000000000000000000000", "0x000000000000000000000000000000000000dead"}


def _weekly_supply(td: TokenData) -> pd.DataFrame | None:
    """Dune only returns weeks with a mint or burn. Fill in the quiet weeks up to the latest price week."""
    s = td.table("supply_weekly")
    if s is None or s.empty:
        return None
    s = s.copy()
    s["week"] = pd.to_datetime(s["week"])
    end = s["week"].max()
    p = td.table("price_weekly")
    if p is not None and not p.empty:
        end = max(end, pd.to_datetime(p["week"]).max())
    weeks = pd.date_range(s["week"].min(), end, freq="7D")
    s = s.groupby("week")[["minted", "burned", "supply"]].last().reindex(weeks)
    s[["minted", "burned"]] = s[["minted", "burned"]].fillna(0.0)
    s["supply"] = s["supply"].ffill()
    return s.rename_axis("week").reset_index()


def _combine(parts: list[str]) -> str:
    if FAIL in parts:
        return FAIL
    if MISSING in parts:
        return MISSING
    return PASS


def facts(td: TokenData) -> dict:
    """Every number the checks use, computed once so the agent can cite them."""
    f: dict = {}
    p = _prices(td)
    f["history_weeks"] = len(p)
    if p:
        f["price"] = p[-1]
    for n, key in ((52, "ret_52w"),):
        if len(p) > n:
            f[key] = p[-1] / p[-1 - n] - 1
    if len(p) >= T["ma_long_weeks"]:
        f["ma_40w"] = mean(p[-T["ma_long_weeks"]:])

    s = _weekly_supply(td)
    if s is not None:
        f["supply"] = float(s["supply"].iloc[-1])
        last = s.tail(27)
        if len(last) >= 2:
            base = float(last["supply"].iloc[0])
            jumps = 0.0
            for i in range(1, len(last)):
                prev = float(last["supply"].iloc[i - 1]) or base
                change = float(last["minted"].iloc[i]) + float(last["burned"].iloc[i])
                if prev and change / prev > T["jump_week_min"]:
                    jumps += change
            f["unscheduled_26w"] = jumps / base if base else None
        if len(s) > 52 and float(s["supply"].iloc[-53]) > 0:
            f["inflation_52w"] = float(s["supply"].iloc[-1]) / float(s["supply"].iloc[-53]) - 1

    d = td.table("dex_weekly")
    if d is not None and not d.empty:
        d = d.sort_values("week").tail(52)
        amt = float(d["token_amount"].sum())
        if amt > 0:
            f["dex_vwap_52w"] = float(d["volume_usd"].sum()) / amt
            if "price" in f:
                f["cost_gap"] = f["price"] / f["dex_vwap_52w"] - 1

    dd = td.table("dex_daily_30d")
    if dd is not None and not dd.empty:
        f["dex_volume_30d_avg"] = float(dd["volume_usd"].mean())
        f["traders_30d_avg"] = float(dd["unique_traders"].mean())

    h = td.table("holders_top")
    if h is not None and not h.empty:
        burned = h["address"].astype(str).str.lower().isin(BURN_ADDRESSES)
        mask = h["exchange"].isna() & ~h["is_contract"].astype(bool) & ~burned
        if "treasury" in h.columns:
            mask &= ~h["treasury"].fillna(False).astype(bool)
        f["top10_share"] = float(h[mask].sort_values("share", ascending=False).head(10)["share"].sum())

    ev = td.table("contract_events")
    if ev is not None:
        f["control_events"] = {str(r["event"]): int(r["n"]) for _, r in ev.iterrows()}
    return f


def level1(td: TokenData, f: dict) -> list[Check]:
    ov = td.overrides
    checks: list[Check] = []

    # 1 · exit risk
    parts, notes = [], []
    if "control_events" not in f:
        parts.append(MISSING)
        notes.append("No contract-event data.")
        value = "no data"
    else:
        used = {k: v for k, v in f["control_events"].items() if v > 0}
        parts.append(FAIL if used else PASS)
        value = "used: " + ", ".join(f"{k} ×{v}" for k, v in used.items()) if used else "no pause, blacklist or freeze events"
    if ov.get("can_freeze") is True:
        parts.append(FAIL)
        notes.append("Marked by hand: the token can be frozen.")
    if ov.get("exploit_last_26w") is True:
        parts.append(FAIL)
        notes.append("Marked by hand: exploit or bridge hack in the last 26 weeks.")
    notes.append("v1 sees only pause/blacklist/freeze events that were actually emitted, not the ability to emit them.")
    checks.append(Check("1", "Exit risk", _combine(parts), value, "none allowed", notes))

    # 2 · structural downtrend
    if f["history_weeks"] <= T["history_weeks"]:
        checks.append(Check("2", "No turnarounds", MISSING,
                            f"only {f['history_weeks']} weeks of price history", "needs 52 weeks"))
    else:
        bad = f["ret_52w"] <= 0 or f["price"] < f["ma_40w"]
        checks.append(Check("2", "No turnarounds", FAIL if bad else PASS,
                            f"12-month {_pct(f['ret_52w'])}; price {_usd(f['price'])} vs 40-week MA {_usd(f['ma_40w'])}",
                            "> 0 and above MA"))

    # 3 · dilution overhang (v2)
    info = []
    if "unlocks_next_13w" in ov:
        info.append(f"Info, filled by hand: {_share(ov['unlocks_next_13w'])} of supply unlocks in the next 13 weeks.")
    checks.append(Check("3", "Dilution overhang", NOT_IN_V1, info[0] if info else "—", "≤ 10% unlocking in 13 weeks"))

    # 4 · erratic supply policy
    if f.get("unscheduled_26w") is None:
        checks.append(Check("4", "Erratic supply policy", MISSING, "no supply data", "≤ 5% in 26 weeks"))
    else:
        checks.append(Check("4", "Erratic supply policy", FAIL if f["unscheduled_26w"] > T["unscheduled_26w_max"] else PASS,
                            f"unscheduled mints/burns {_share(f['unscheduled_26w'])} of supply in 26 weeks", "≤ 5% in 26 weeks",
                            ["Issuance-schedule changes by governance are not checked in v1."]))

    # 5 · overheated
    if "cost_gap" not in f:
        checks.append(Check("5", "Overheated", MISSING, "no DEX trades to estimate what holders paid", "≤ +75%"))
    else:
        checks.append(Check("5", "Overheated", FAIL if f["cost_gap"] > T["cost_gap_max"] else PASS,
                            f"price {_pct(f['cost_gap'])} vs 52-week DEX average price {_usd(f['dex_vwap_52w'])}",
                            "≤ +75%", ["Market cap / fees for tokens with fee revenue comes in v2."]))

    # 6 · pegs and control
    parts, vals = [], []
    if ov.get("is_stablecoin") or ov.get("is_wrapped"):
        parts.append(FAIL)
        vals.append("stablecoin or wrapped/bridged token")
    control = ov.get("control")
    if control is None:
        parts.append(MISSING)
        vals.append("admin key / mint authority not filled in yet")
    else:
        parts.append(FAIL if control == "unprotected" else PASS)
        vals.append({"none": "no admin key or mint authority",
                     "timelock": f"admin actions behind a {ov.get('timelock_hours', '?')}-hour timelock",
                     "unprotected": "admin key or mint authority without a timelock"}.get(control, control))
    if "top10_share" not in f:
        parts.append(MISSING)
        vals.append("no holder data")
    else:
        parts.append(FAIL if f["top10_share"] > T["top10_max"] else PASS)
        vals.append(f"top-10 holders {_share(f['top10_share'])} (excl. exchanges, contracts)")
    checks.append(Check("6", "Pegs and control", _combine(parts), "; ".join(vals), "no peg; timelock; ≤ 40%",
                        ["Admin key and mint authority are filled in by hand in overrides.json."]))

    # 7 · net dilution (v2)
    v = f"Info: supply {_pct(f['inflation_52w'])} over 52 weeks" if "inflation_52w" in f else "—"
    checks.append(Check("7", "Net dilution", NOT_IN_V1, v, "≤ 10% a year"))

    # 8 · liquidity
    if "dex_volume_30d_avg" not in f:
        checks.append(Check("8", "Insufficient liquidity", MISSING, "no DEX data for the last 30 days", "≥ $1M; ≥ 500"))
    else:
        bad = f["dex_volume_30d_avg"] < T["dex_volume_min"] or f["traders_30d_avg"] < T["unique_traders_min"]
        checks.append(Check("8", "Insufficient liquidity", FAIL if bad else PASS,
                            f"30-day avg DEX volume {_usd(f['dex_volume_30d_avg'])} a day; {f['traders_30d_avg']:.0f} unique traders a day",
                            "≥ $1M; ≥ 500"))

    # 9 · long-term foundation (LLM judges)
    found = (td.judgments or {}).get("foundation")
    if not found:
        checks.append(Check("9", "Long-term foundation", MISSING, "LLM judges haven't run for this token yet",
                            "idea, people, organisation"))
    else:
        verdicts = {j["id"]: j["verdict"] for j in found}
        parts = [FAIL if v == "fail" else MISSING if v == "unknown" else PASS for v in verdicts.values()]
        names = {c["id"]: c["name"].lower() for c in FOUNDATION}
        value = "; ".join(f"{names.get(k, k)}: {v}" for k, v in verdicts.items())
        notes = [f"{j['name']}: {j['reason']}" for j in found if j["verdict"] != "pass"]
        checks.append(Check("9", "Long-term foundation", _combine(parts), value, "all three pass", notes))
    return checks


def level2(td: TokenData) -> tuple[list[Check], dict]:
    """Prasad's quality: six LLM-judged criteria assembled into one score."""
    q = quality_score(td.judgments)
    rows = []
    for j in (td.judgments or {}).get("quality", []):
        sc = j.get("score")
        status = MISSING if sc is None else FAIL if sc <= 1 else PASS
        rows.append(Check(j["id"], j["name"], status, f"{'?' if sc is None else sc}/5 · {j.get('reason', '')}", ""))
    rows.append(Check("quality", "Quality score", q["status"],
                      f"{q['score']}/100 · {q['why']}" if q["score"] is not None else q["why"], "≥ 60, no criterion ≤ 1"))
    return rows, q


def evaluate(td: TokenData, today: date | None = None) -> Result:
    today = today or date.today()
    f = facts(td)
    l1 = level1(td, f)
    l2, q = level2(td)
    f["quality_score"] = q["score"]
    fails = [c for c in l1 if c.status == FAIL]
    missing = [c for c in l1 if c.status == MISSING]
    if fails:
        verdict = EXCLUDED
        until = (today + timedelta(weeks=EXCLUSION_WEEKS)).isoformat()
        reasons = [f"{c.id} · {c.name}: {c.value}" for c in fails]
    elif missing:
        verdict, until = SKIPPED, None
        reasons = [f"{c.id} · {c.name}: {c.value}" for c in missing]
    elif q["status"] == MISSING:
        verdict, until, reasons = SKIPPED, None, [f"Quality: {q['why']}"]
    elif q["status"] == PASS:
        verdict, until, reasons = ELIGIBLE, None, []
    else:
        verdict, until, reasons = NOT_ELIGIBLE, None, [f"Quality: {q['why']}"]
    return Result(td.symbol, today.isoformat(), l1, l2, verdict, until, reasons, f)

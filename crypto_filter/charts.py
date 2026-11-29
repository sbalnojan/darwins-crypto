"""Altair charts for the notebook. Blue = the token, orange = a threshold or a warning."""

from __future__ import annotations

import altair as alt
import pandas as pd

from .config import T
from .data import TokenData

BLUE, ORANGE, GREY = "#1F5FBF", "#C2620F", "#8A877F"


def _empty(title: str) -> alt.Chart:
    return alt.Chart(pd.DataFrame({"x": [0], "y": [0], "t": ["no data"]})).mark_text(color=GREY).encode(
        x=alt.X("x:Q", axis=None), y=alt.Y("y:Q", axis=None), text="t:N").properties(title=title, width=420, height=200)


def price(td: TokenData) -> alt.Chart:
    df = td.table("price_weekly")
    if df is None or df.empty:
        return _empty("Price")
    d = df.sort_values("week").copy()
    d["week"] = pd.to_datetime(d["week"])
    d["MA 13w"] = d["price_usd"].rolling(T["ma_short_weeks"]).mean()
    d["MA 40w"] = d["price_usd"].rolling(T["ma_long_weeks"]).mean()
    long = d.melt("week", ["price_usd", "MA 13w", "MA 40w"], var_name="series", value_name="usd").dropna()
    long["series"] = long["series"].replace({"price_usd": "Price"})
    return alt.Chart(long).mark_line().encode(
        x=alt.X("week:T", title=None), y=alt.Y("usd:Q", title="USD"),
        color=alt.Color("series:N", scale=alt.Scale(domain=["Price", "MA 13w", "MA 40w"], range=[BLUE, ORANGE, GREY]), title=None),
        strokeDash=alt.condition("datum.series == 'MA 40w'", alt.value([5, 4]), alt.value([1, 0])),
    ).properties(title=f"Price, {len(d)} weeks, with 13- and 40-week averages", width=420, height=200)


def supply(td: TokenData) -> alt.Chart:
    from .rules import _weekly_supply
    d = _weekly_supply(td)
    if d is None:
        return _empty("Supply")
    d = d.tail(70)
    return alt.Chart(d).mark_line(interpolate="step-after", color=BLUE).encode(
        x=alt.X("week:T", title=None), y=alt.Y("supply:Q", title="tokens", scale=alt.Scale(zero=False)),
        tooltip=["week:T", "supply:Q", "minted:Q", "burned:Q"],
    ).properties(title="Circulating supply (mints minus burns)", width=420, height=200)


def holders(td: TokenData) -> alt.Chart:
    df = td.table("holders_top")
    if df is None or df.empty:
        return _empty("Holders")
    d = df.copy()
    d["kind"] = "wallet"
    d.loc[d["is_contract"].astype(bool), "kind"] = "contract (not counted)"
    d.loc[d["exchange"].notna(), "kind"] = "exchange (not counted)"
    from .rules import BURN_ADDRESSES
    d = d[~d["address"].astype(str).str.lower().isin(BURN_ADDRESSES)]
    d = d.sort_values("share", ascending=False).head(15)
    a = d["address"].astype(str)
    d["label"] = (a.str[:6] + "…" + a.str[-4:]).where(a.str.len() > 12, a)
    bars = alt.Chart(d).mark_bar().encode(
        y=alt.Y("label:N", sort="-x", title=None), x=alt.X("share:Q", axis=alt.Axis(format="%"), title="share of supply"),
        color=alt.Color("kind:N", scale=alt.Scale(domain=["wallet", "contract (not counted)", "exchange (not counted)"],
                                                   range=[BLUE, GREY, "#C9C5BB"]), title=None),
        tooltip=["address:N", alt.Tooltip("share:Q", format=".1%"), "exchange:N", "kind:N"])
    return bars.properties(title=f"Top holders · top-10 wallets must stay ≤ {T['top10_max']:.0%}", width=420, height=220)


def dex(td: TokenData) -> alt.Chart:
    df = td.table("dex_weekly")
    if df is None or df.empty:
        return _empty("DEX volume")
    d = df.sort_values("week").tail(26).copy()
    d["week"] = pd.to_datetime(d["week"])
    d["per_day"] = d["volume_usd"] / 7
    bars = alt.Chart(d).mark_bar(color=BLUE).encode(
        x=alt.X("week:T", title=None), y=alt.Y("per_day:Q", title="USD a day"), tooltip=["week:T", alt.Tooltip("per_day:Q", format="$,.0f")])
    rule = alt.Chart(pd.DataFrame({"y": [T["dex_volume_min"]]})).mark_rule(color=ORANGE, strokeDash=[4, 3]).encode(y="y:Q")
    return (bars + rule).properties(title="DEX volume per day, last 26 weeks (orange: $1M minimum)", width=420, height=200)

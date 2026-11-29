"""Altair charts for the notebook, dark. Cyan = the token, amber = a threshold, slate = context."""

from __future__ import annotations

import altair as alt
import pandas as pd

from .config import T
from .data import TokenData

BLUE, ORANGE, GREY = "#22D3EE", "#F59E0B", "#64748B"


def _style(chart: alt.Chart) -> alt.Chart:
    """Transparent background, mono labels, faint grid."""
    return (chart.configure(background="transparent", font="JetBrains Mono")
            .configure_view(stroke=None)
            .configure_axis(labelColor="#8B98A9", titleColor="#8B98A9", gridColor="#1A212C", domainColor="#2A3444",
                            tickColor="#2A3444", labelFont="JetBrains Mono", titleFont="JetBrains Mono", labelFontSize=10,
                            titleFontSize=10, titleFontWeight="normal")
            .configure_title(color="#E6EDF3", font="Space Grotesk", fontSize=14, fontWeight=600, anchor="start", offset=12)
            .configure_legend(labelColor="#C9D3DE", titleColor="#8B98A9", labelFont="JetBrains Mono", labelFontSize=10,
                              orient="top", direction="horizontal"))


def _empty(title: str) -> alt.Chart:
    return _style(alt.Chart(pd.DataFrame({"x": [0], "y": [0], "t": ["no data"]})).mark_text(color=GREY).encode(
        x=alt.X("x:Q", axis=None), y=alt.Y("y:Q", axis=None), text="t:N").properties(title=title, width="container", height=210))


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
    chart = alt.Chart(long).mark_line(strokeWidth=2).encode(
        x=alt.X("week:T", title=None), y=alt.Y("usd:Q", title="USD"),
        color=alt.Color("series:N", scale=alt.Scale(domain=["Price", "MA 13w", "MA 40w"], range=[BLUE, ORANGE, GREY]), title=None),
        strokeDash=alt.condition("datum.series == 'MA 40w'", alt.value([5, 4]), alt.value([1, 0])),
    ).properties(title=f"Price · {len(d)} weeks · 13w and 40w averages", width="container", height=210)
    return _style(chart)


def supply(td: TokenData) -> alt.Chart:
    from .rules import _weekly_supply
    d = _weekly_supply(td)
    if d is None:
        return _empty("Supply")
    d = d.tail(70)
    chart = alt.Chart(d).mark_area(interpolate="step-after", line={"color": BLUE, "strokeWidth": 2},
                                   color=alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                                                      stops=[alt.GradientStop(color="rgba(34,211,238,0)", offset=0),
                                                             alt.GradientStop(color="rgba(34,211,238,0.25)", offset=1)])).encode(
        x=alt.X("week:T", title=None), y=alt.Y("supply:Q", title="tokens", scale=alt.Scale(zero=False), axis=alt.Axis(format="~s", labelExpr="replace(datum.label, 'G', 'B')")),
        tooltip=["week:T", "supply:Q", "minted:Q", "burned:Q"],
    ).properties(title="Supply · mints minus burns", width="container", height=210)
    return _style(chart)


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
    bars = alt.Chart(d).mark_bar(cornerRadiusEnd=2).encode(
        y=alt.Y("label:N", sort="-x", title=None), x=alt.X("share:Q", axis=alt.Axis(format="%"), title="share of supply"),
        color=alt.Color("kind:N", scale=alt.Scale(domain=["wallet", "contract (not counted)", "exchange (not counted)"],
                                                   range=[BLUE, GREY, "#334155"]), title=None),
        tooltip=["address:N", alt.Tooltip("share:Q", format=".1%"), "exchange:N", "kind:N"])
    return _style(bars.properties(title=f"Top holders · top-10 wallets ≤ {T['top10_max']:.0%}", width="container", height=230))


def dex(td: TokenData) -> alt.Chart:
    df = td.table("dex_weekly")
    if df is None or df.empty:
        return _empty("DEX volume")
    d = df.sort_values("week").tail(26).copy()
    d["week"] = pd.to_datetime(d["week"])
    d["per_day"] = d["volume_usd"] / 7
    bars = alt.Chart(d).mark_bar(color=BLUE, opacity=0.85, cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("week:T", title=None), y=alt.Y("per_day:Q", title="USD a day", axis=alt.Axis(format="$~s")), tooltip=["week:T", alt.Tooltip("per_day:Q", format="$,.0f")])
    rule = alt.Chart(pd.DataFrame({"y": [T["dex_volume_min"]]})).mark_rule(color=ORANGE, strokeDash=[4, 3]).encode(y="y:Q")
    return _style((bars + rule).properties(title="DEX volume / day · 26 weeks · amber = $1M floor", width="container", height=230))

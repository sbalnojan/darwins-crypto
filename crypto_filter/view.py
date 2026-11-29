"""HTML for the notebook: token card, check tables, verdict. Dark, on-chain look.

Colors: cyan = pass, amber = fail, slate = missing / not built yet. They differ in lightness
as well as hue, so they still read for colour-blind viewers.
"""

from __future__ import annotations

import re
from html import escape

from .data import TokenData
from .rules import Check, ELIGIBLE, EXCLUDED, FAIL, MISSING, NOT_ELIGIBLE, NOT_IN_V1, PASS, Result, SKIPPED

CYAN, AMBER, SLATE, INK, MUTED, LINE = "#22D3EE", "#F59E0B", "#94A3B8", "#E6EDF3", "#8B98A9", "#1E2633"

EXPLORERS = {
    "ethereum": "https://etherscan.io/token/",
    "base": "https://basescan.org/token/",
    "arbitrum": "https://arbiscan.io/token/",
    "optimism": "https://optimistic.etherscan.io/token/",
    "polygon": "https://polygonscan.com/token/",
    "bnb": "https://bscscan.com/token/",
}

STYLE = """<style>
.dc{font-family:'Inter',system-ui,sans-serif;color:#E6EDF3}
.dc .mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace}
.dc .label{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#8B98A9}
.dc.card,.dc .card{background:linear-gradient(180deg,#0F141C,#0B0F15);border:1px solid #1E2633;border-radius:10px;padding:20px 22px}
.dc table{width:100%;border-collapse:collapse}
.dc td,.dc th{padding:10px 12px;border-bottom:1px solid #1A212C;text-align:left;vertical-align:top;font-size:13.5px;color:#C9D3DE}
.dc th{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:#6B7787;font-weight:500}
.dc tr:last-child td{border-bottom:0}
.dc td.v{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:12.5px;color:#E6EDF3}
.dc td .note{font-family:'Inter',sans-serif;color:#6B7787;font-size:12px;margin-top:4px}
.dc .chip{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:600;letter-spacing:.06em;padding:3px 9px;border-radius:4px;white-space:nowrap}
.dc .stat{display:flex;flex-direction:column;gap:4px;min-width:120px}
.dc .stat b{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:18px;font-weight:600;color:#E6EDF3}
.dc a{color:#67E8F9;text-decoration:none}.dc a:hover{text-decoration:underline}
</style>"""

CHIP = {
    PASS: f"background:rgba(34,211,238,.10);color:#67E8F9;border:1px solid rgba(34,211,238,.35)",
    FAIL: f"background:rgba(245,158,11,.12);color:#FBBF24;border:1px solid rgba(245,158,11,.45)",
    MISSING: f"background:rgba(148,163,184,.10);color:#CBD5E1;border:1px solid rgba(148,163,184,.35)",
    NOT_IN_V1: f"color:#8B98A9;border:1px dashed #3A4556",
}
LABEL = {MISSING: "MISSING → SKIP"}

VERDICT = {
    ELIGIBLE: (CYAN, "ELIGIBLE", "on v1 checks"),
    EXCLUDED: (AMBER, "EXCLUDED", ""),
    SKIPPED: (SLATE, "SKIPPED", "missing data"),
    NOT_ELIGIBLE: (SLATE, "NOT ELIGIBLE", "no exclusion, quality too low"),
}


def chip(status: str) -> str:
    return f'<span class="chip" style="{CHIP[status]}">{LABEL.get(status, status)}</span>'


def _short(addr: str) -> str:
    return addr if len(addr) < 14 else f"{addr[:6]}…{addr[-4:]}"


def _pct(x) -> str:
    return "—" if x is None else f"{x * 100:+.1f}%"


def _usd(x) -> str:
    if x is None:
        return "—"
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if x >= div:
            return f"${x / div:.1f}{suf}"
    return f"${x:,.2f}" if x >= 1 else f"${x:.4f}"


def _color(x) -> str:
    return MUTED if x is None else (CYAN if x > 0 else AMBER)


def section(n: int, title: str, sub: str = "") -> str:
    sub_html = f'<div style="color:#8B98A9;font-size:13.5px;margin-top:6px">{escape(sub)}</div>' if sub else ""
    return (STYLE + f'<div class="dc" style="margin:18px 0 4px"><div class="label" style="color:#22D3EE">{n:02d}</div>'
            f'<div style="font-family:\'Space Grotesk\',Inter,sans-serif;font-size:22px;font-weight:600;letter-spacing:-.01em">'
            f'{escape(title)}</div>{sub_html}</div>')


def hero() -> str:
    return STYLE + """<div class="dc" style="padding:28px 0 8px">
<div class="label" style="color:#22D3EE">sven balnojan</div>
<div style="font-family:'Space Grotesk',Inter,sans-serif;font-size:40px;font-weight:700;letter-spacing:-.02em;line-height:1.1;margin-top:10px">
Crypto investing like Darwin <span style="color:#8B98A9;font-weight:500">· part 1</span></div>
<div style="color:#8B98A9;font-size:15px;line-height:1.55;margin-top:10px;max-width:760px">
I'm trying Pulak Prasad's way of investing on tokens: first rule out everything I shouldn't own, then judge what's left
on quality and price. The numbers come from Dune; the judgment calls come from LLM judges with a fixed rubric.
Not investment advice.</div></div>"""


def token_card(td: TokenData, result: Result) -> str:
    f = result.facts
    chain = td.meta.get("chain", "?")
    addr = td.meta.get("address", "")
    color, word, sub = VERDICT[result.verdict]
    if td.is_sample:
        where = f'<span class="mono" style="color:#8B98A9">{escape(_short(addr))}</span> · <span style="color:#FBBF24">fictional sample</span>'
    else:
        url = EXPLORERS.get(chain, "")
        link = f'<a class="mono" href="{url}{escape(addr)}" target="_blank">{escape(_short(addr))} ↗</a>' if url else escape(_short(addr))
        where = f'{link} · <span class="mono" style="color:#6B7787">fetched {escape(td.meta.get("fetched_at", "?")[:16].replace("T", " "))} UTC</span>'
    stats = [
        ("price", _usd(f.get("price")), "#E6EDF3"),
        ("12 months", _pct(f.get("ret_52w")), _color(f.get("ret_52w"))),
        ("quality", "—" if f.get("quality_score") is None else f"{f['quality_score']}/100",
         MUTED if f.get("quality_score") is None else (CYAN if f["quality_score"] >= 60 else AMBER)),
        ("dex vol / day", _usd(f.get("dex_volume_30d_avg")), "#E6EDF3"),
        ("top-10 wallets", "—" if f.get("top10_share") is None else f"{f['top10_share'] * 100:.1f}%", "#E6EDF3"),
        ("history", f"{f.get('history_weeks', 0)} wk", "#E6EDF3"),
    ]
    stat_html = "".join(f'<div class="stat"><span class="label">{k}</span><b style="color:{c}">{v}</b></div>' for k, v, c in stats)
    until = f'<div class="mono" style="color:{color};font-size:12px;margin-top:4px">until {result.until}</div>' if result.until else (
        f'<div style="color:#8B98A9;font-size:12px;margin-top:4px">{sub}</div>' if sub else "")
    return STYLE + f"""<div class="dc card" style="display:flex;flex-direction:column;gap:18px;border-color:{color}55;box-shadow:0 0 0 1px {color}14,0 0 40px {color}12">
<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap">
 <div style="display:flex;flex-direction:column;gap:6px">
  <div style="display:flex;align-items:center;gap:10px">
   <span style="font-family:'Space Grotesk',Inter,sans-serif;font-size:34px;font-weight:700;letter-spacing:-.01em">{escape(td.symbol)}</span>
   <span class="mono" style="font-size:11px;letter-spacing:.08em;text-transform:uppercase;padding:3px 8px;border-radius:4px;border:1px solid #2A3444;color:#C9D3DE">● {escape(chain)}</span>
  </div>
  <div style="font-size:13px;color:#8B98A9">{where}</div>
 </div>
 <div style="text-align:right">
  <div class="mono" style="font-size:20px;font-weight:700;letter-spacing:.08em;color:{color};padding:8px 14px;border:1px solid {color}66;border-radius:6px;background:{color}14">{word}</div>
  {until}
 </div>
</div>
<div style="display:flex;gap:28px;flex-wrap:wrap;padding-top:14px;border-top:1px solid #1A212C">{stat_html}</div>
</div>"""


def checks_table(checks: list[Check], with_threshold: bool = True) -> str:
    head = "<th>Check</th><th>Value</th>" + ("<th>Threshold</th>" if with_threshold else "") + "<th>Status</th>"
    rows = []
    for c in checks:
        name = (f'<span class="mono" style="color:#6B7787">{c.id}</span>&nbsp; {escape(c.name)}' if c.id.isdigit()
                else escape(c.name))
        notes = "".join(f'<div class="note">{escape(n)}</div>' for n in c.notes)
        thr = f'<td class="mono" style="color:#8B98A9;font-size:12px">{escape(c.threshold)}</td>' if with_threshold else ""
        rows.append(f'<tr><td style="width:24%">{name}</td><td class="v">{escape(c.value)}{notes}</td>{thr}<td>{chip(c.status)}</td></tr>')
    return STYLE + f'<div class="dc card" style="padding:6px 10px"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def counts(checks: list[Check]) -> str:
    n = {s: sum(c.status == s for c in checks) for s in (PASS, FAIL, MISSING, NOT_IN_V1)}
    parts = [f"{n[PASS]} pass", f"{n[FAIL]} fail"]
    if n[MISSING]:
        parts.append(f"{n[MISSING]} missing")
    if n[NOT_IN_V1]:
        parts.append(f"{n[NOT_IN_V1]} not in v1")
    return " · ".join(parts)


def verdict(result: Result) -> str:
    color, word, _ = VERDICT[result.verdict]
    if result.verdict == ELIGIBLE:
        title, body = "Eligible on v1 checks", ("Nothing ruled it out, and the judges see high quality. That earns a closer "
                                                "look, not a buy. Checks marked not in v1 haven't run yet.")
    elif result.verdict == EXCLUDED:
        title, body = f"Excluded until {result.until}", ("No consideration for 13 weeks; the clock restarts if a condition comes back. "
                                                         "A great score elsewhere doesn't make up for this.")
    elif result.verdict == SKIPPED:
        title, body = "Skipped: missing data", "Missing or ambiguous data means skip."
    else:
        title, body = "Not eligible", "Nothing ruled it out, but the quality isn't there. Not excluded, so it can be judged again later."
    reasons = "".join(f'<li class="mono" style="font-size:12.5px;color:#C9D3DE;margin:4px 0">{escape(r)}</li>' for r in result.reasons)
    reasons_html = f'<ul style="margin:12px 0 0;padding-left:18px">{reasons}</ul>' if reasons else ""
    return STYLE + f"""<div class="dc card" style="border-left:3px solid {color};box-shadow:0 0 40px {color}10">
<div class="label" style="color:{color}">verdict · {word.lower()}</div>
<div style="font-family:'Space Grotesk',Inter,sans-serif;font-size:26px;font-weight:600;margin-top:6px">{escape(title)}</div>
<div style="color:#8B98A9;font-size:14px;margin-top:6px;line-height:1.5">{escape(body)}</div>{reasons_html}</div>"""


def _dots(score) -> str:
    if score is None:
        return '<span class="mono" style="color:#8B98A9">unknown</span>'
    color = AMBER if score <= 1 else CYAN
    on = f'<span style="color:{color}">●</span>' * score
    off = '<span style="color:#2A3444">●</span>' * (5 - score)
    return f'<span class="mono" style="letter-spacing:3px;font-size:13px">{on}{off}</span>'


def _verdict_tag(v: str) -> str:
    return chip({"pass": PASS, "fail": FAIL, "unknown": MISSING}[v]).replace("MISSING → SKIP", "UNKNOWN")


_MD_LINK = re.compile(r"\(?\[([^\]]+)\]\((https?://[^)\s]+)\)\)?")


def _linkify(text: str) -> str:
    """Escape a judge's text, turning its markdown links into short links without tracking parameters."""
    out, last = [], 0
    for m in _MD_LINK.finditer(text):
        out.append(escape(text[last:m.start()]))
        url = re.sub(r"[?&]utm_[^&]+", "", m.group(2))
        out.append(f'<a href="{escape(url)}" target="_blank">{escape(m.group(1))} ↗</a>')
        last = m.end()
    out.append(escape(text[last:]))
    return "".join(out)


def _judge_row(name: str, mark: str, j: dict) -> str:
    ev = j.get("evidence") or []
    ev_html = "".join(f'<li>{_linkify(e)}</li>' for e in ev[:4])
    ev_block = (f'<details style="margin-top:6px"><summary class="mono" style="color:#6B7787;font-size:11px;cursor:pointer">'
                f'evidence ({len(ev)}) · confidence {escape(j.get("confidence", "?"))}</summary>'
                f'<ul style="margin:6px 0 0;padding-left:18px;color:#8B98A9;font-size:12px">{ev_html}</ul></details>') if ev else ""
    return (f'<tr><td style="width:24%">{escape(name)}</td><td style="width:18%">{mark}</td>'
            f'<td><div style="color:#C9D3DE;font-size:13px;line-height:1.5">{_linkify(j.get("reason", ""))}</div>{ev_block}</td></tr>')


def judges_panel(td: TokenData, result: Result) -> str:
    j = td.judgments
    if not j:
        return STYLE + ('<div class="dc card" style="color:#8B98A9;font-size:14px">The LLM judges haven\'t run for this token yet. '
                        'Until they do, exclusion 9 and the quality score count as missing data, so the token is skipped.</div>')
    q = next(c for c in result.quality if c.id == "quality")
    score = result.facts.get("quality_score")
    color = CYAN if q.status == PASS else AMBER if q.status == FAIL else SLATE
    sample = ' · <span style="color:#FBBF24">fictional sample judgments</span>' if td.is_sample else ""
    head = (f'<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:8px">'
            f'<div><div class="label">quality score · six judges</div>'
            f'<div class="mono" style="font-size:40px;font-weight:700;color:{color};line-height:1.1">{"—" if score is None else score}'
            f'<span style="font-size:16px;color:#6B7787">/100</span></div></div>'
            f'<div style="text-align:right">{chip(q.status)}<div style="color:#8B98A9;font-size:12px;margin-top:6px">'
            f'pass: ≥ 60 and no criterion ≤ 1</div></div></div>')
    qrows = "".join(_judge_row(x["name"], _dots(x.get("score")), x) for x in j.get("quality", []))
    frows = "".join(_judge_row(x["name"], _verdict_tag(x["verdict"]), x) for x in j.get("foundation", []))
    meta = (f'<div class="mono" style="color:#6B7787;font-size:11px;margin-top:10px">judged by {escape(j.get("model", "?"))}'
            f'{" with web search" if j.get("web_search") else ""} · {escape(str(j.get("at", ""))[:16].replace("T", " "))} UTC{sample}</div>')
    return STYLE + (f'<div class="dc card">{head}<table><tbody>{qrows}</tbody></table>'
                    f'<div class="label" style="margin:18px 0 4px">long-term foundation · exclusion 9 · three judges</div>'
                    f'<table><tbody>{frows}</tbody></table>{meta}</div>')

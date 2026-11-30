"""HTML for the notebook. Dark and plain: straight edges, one accent per meaning, no effects.

Colors: cyan = pass, amber = fail, slate = missing. They differ in lightness as well as hue,
so they still read for colour-blind viewers.
"""

from __future__ import annotations

import re
from html import escape

from . import explain
from .data import TokenData
from .rules import Check, ELIGIBLE, EXCLUDED, FAIL, MISSING, NOT_ELIGIBLE, NOT_IN_V1, PASS, Result, SKIPPED

CYAN, AMBER, SLATE, INK, MUTED, LINE = "#22D3EE", "#F59E0B", "#94A3B8", "#E6EDF3", "#8B98A9", "#232B37"

EXPLORERS = {
    "ethereum": "https://etherscan.io/token/",
    "base": "https://basescan.org/token/",
    "arbitrum": "https://arbiscan.io/token/",
    "optimism": "https://optimistic.etherscan.io/token/",
    "polygon": "https://polygonscan.com/token/",
    "bnb": "https://bscscan.com/token/",
}

STYLE = """<style>
.dc-talk{display:inline-block;border:1px solid #155E6B;padding:7px 12px;border-radius:2px;font-size:12.5px;color:#67E8F9;text-decoration:none}
.dc-talk:hover{background:#0E2A31}
.dc{font-family:'Inter',system-ui,sans-serif;color:#E6EDF3}
.dc .mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace}
.dc .label{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#8B98A9}
.dc.card,.dc .card{background:#0D1117;border:1px solid #232B37;border-radius:2px;padding:18px 20px}
.dc table{width:100%;border-collapse:collapse}
.dc td,.dc th{padding:10px 12px;border-bottom:1px solid #1A212C;text-align:left;vertical-align:top;font-size:13.5px;color:#C9D3DE}
.dc th{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:#6B7787;font-weight:500}
.dc tr:last-child td{border-bottom:0}
.dc .found{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:12px;color:#8B98A9;margin-top:4px}
.dc .note{color:#6B7787;font-size:12px;margin-top:3px}
.dc .chip{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:600;letter-spacing:.04em;padding:2px 7px;border-radius:2px;white-space:nowrap}
.dc a{color:#67E8F9;text-decoration:none}.dc a:hover{text-decoration:underline}
.dc .tile{border:1px solid #232B37;border-radius:2px;padding:8px 10px;display:flex;flex-direction:column;gap:3px;min-width:0}
</style>"""

CHIP = {
    PASS: "background:#0E2A31;color:#67E8F9;border:1px solid #155E6B",
    FAIL: "background:#2D1F08;color:#FBBF24;border:1px solid #7A5410",
    MISSING: "background:#1A1F27;color:#CBD5E1;border:1px solid #3A4556",
    NOT_IN_V1: "color:#8B98A9;border:1px dashed #3A4556",
}
COLOR = {PASS: CYAN, FAIL: AMBER, MISSING: SLATE, NOT_IN_V1: SLATE}
LABEL = {MISSING: "MISSING"}

VERDICT = {
    ELIGIBLE: (CYAN, "ELIGIBLE"),
    EXCLUDED: (AMBER, "EXCLUDED"),
    SKIPPED: (SLATE, "SKIPPED"),
    NOT_ELIGIBLE: (SLATE, "NOT ELIGIBLE"),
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


def section(n: int, title: str, sub: str = "", anchor: str = "") -> str:
    sub_html = f'<div style="color:#8B98A9;font-size:13.5px;margin-top:6px;max-width:820px;line-height:1.5">{escape(sub)}</div>' if sub else ""
    aid = f' id="{anchor}"' if anchor else ""
    return (STYLE + f'<div class="dc"{aid} style="margin:22px 0 4px;padding-top:14px;border-top:1px solid #232B37">'
            f'<div style="font-size:20px;font-weight:600"><span class="mono" style="color:#6B7787;font-size:14px;margin-right:10px">{n:02d}</span>'
            f'{escape(title)}</div>{sub_html}</div>')


def hero() -> str:
    return STYLE + """<div class="dc" style="padding:24px 0 6px">
<div class="label">Sven Balnojan</div>
<div style="font-size:34px;font-weight:600;letter-spacing:-.01em;line-height:1.15;margin-top:8px">Crypto investing like Darwin, part 1</div>
<div style="color:#8B98A9;font-size:15px;line-height:1.55;margin-top:10px;max-width:760px">
I'm trying Pulak Prasad's way of investing on tokens: first rule out everything I shouldn't own, then judge what's left
on quality and price. The numbers come from Dune. Facts that aren't on-chain, and the judgment calls, come from LLM calls
with web search, one question per call. Not investment advice.</div></div>"""


def token_card(td: TokenData, result: Result) -> str:
    """The top of the page: token, verdict, key numbers, and every exclusion at a glance."""
    f = result.facts
    chain = td.meta.get("chain", "?")
    addr = td.meta.get("address", "")
    color, word = VERDICT[result.verdict]
    if td.is_sample:
        where = f'<span class="mono">{escape(_short(addr))}</span> · <span style="color:#FBBF24">fictional sample</span>'
    else:
        url = EXPLORERS.get(chain, "")
        link = f'<a class="mono" href="{url}{escape(addr)}" target="_blank">{escape(_short(addr))} ↗</a>' if url else escape(_short(addr))
        where = f'{link} · <span class="mono">fetched {escape(td.meta.get("fetched_at", "?")[:16].replace("T", " "))} UTC</span>'
    until = f'until {result.until}' if result.until else ""
    q = f.get("quality_score")
    stats = [("price", _usd(f.get("price"))), ("12 months", _pct(f.get("ret_52w"))),
             ("dex volume / day", _usd(f.get("dex_volume_30d_avg"))),
             ("top-10 wallets", "—" if f.get("top10_share") is None else f"{f['top10_share'] * 100:.1f}%"),
             ("history", f"{f.get('history_weeks', 0)} weeks")]
    stat_html = "".join(f'<div><div class="label">{k}</div><div class="mono" style="font-size:16px;margin-top:3px">{v}</div></div>'
                        for k, v in stats)
    tiles = "".join(
        f'<div class="tile" style="border-left:3px solid {COLOR[c.status]}"><span class="mono" style="font-size:11px;color:#6B7787">{c.id}</span>'
        f'<span style="font-size:12.5px;line-height:1.25">{escape(c.name)}</span></div>' for c in result.checks)
    qstatus = next((c.status for c in result.quality if c.id == "quality"), MISSING)
    tiles += (f'<div class="tile" style="border-left:3px solid {COLOR[qstatus]}"><span class="mono" style="font-size:11px;color:#6B7787">Q</span>'
              f'<span style="font-size:12.5px;line-height:1.25">Quality {"—" if q is None else f"{q}/100"}</span></div>')
    reasons = "".join(f'<div class="mono" style="font-size:12px;color:#C9D3DE;margin-top:3px">{escape(r)}</div>' for r in result.reasons)
    return STYLE + f"""<div class="dc card" style="display:flex;flex-direction:column;gap:16px">
<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap">
 <div>
  <div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:30px;font-weight:600">{escape(td.symbol)}</span>
   <span class="mono" style="font-size:12px;color:#8B98A9">{escape(chain)}</span></div>
  <div style="font-size:13px;color:#8B98A9;margin-top:4px">{where}</div>
 </div>
 <div style="text-align:right">
  <div class="mono" style="font-size:16px;font-weight:700;letter-spacing:.06em;color:#0D1117;background:{color};padding:6px 12px;border-radius:2px;display:inline-block">{word}</div>
  <div class="mono" style="color:{color};font-size:12px;margin-top:5px">{until}</div>
 </div>
</div>
<div style="display:flex;gap:28px;flex-wrap:wrap">{stat_html}</div>
<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:6px">{tiles}</div>
{f'<div>{reasons}</div>' if reasons else ''}
<div style="display:flex;gap:8px;flex-wrap:wrap"><a href="#talk" class="mono dc-talk">Let's talk about it ↓</a><a href="#save" class="mono dc-talk">Save to the log ↓</a></div>
</div>"""


def checks_table(td: TokenData, checks: list[Check]) -> str:
    rows = []
    for c in checks:
        s = explain.sentence(td.explanations, c)
        text = f'<div style="color:#E6EDF3;line-height:1.5">{escape(s)}</div>' if s else ""
        notes = "".join(f'<div class="note">{_linkify(n)}</div>' for n in c.notes)
        rows.append(f'<tr><td style="width:20%"><span class="mono" style="color:#6B7787">{c.id}</span>&nbsp; {escape(c.name)}</td>'
                    f'<td>{text}<div class="found">{escape(c.value)}</div>{notes}</td>'
                    f'<td class="mono" style="color:#8B98A9;font-size:12px;width:16%">{escape(c.threshold)}</td>'
                    f'<td style="width:9%">{chip(c.status)}</td></tr>')
    head = "<th>Exclusion</th><th>What it means here</th><th>Rule</th><th>Status</th>"
    return STYLE + f'<div class="dc card" style="padding:4px 8px"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def counts(checks: list[Check]) -> str:
    n = {s: sum(c.status == s for c in checks) for s in (PASS, FAIL, MISSING)}
    parts = [f"{n[PASS]} pass", f"{n[FAIL]} fail"]
    if n[MISSING]:
        parts.append(f"{n[MISSING]} missing")
    return " · ".join(parts)


_MD_LINK = re.compile(r"\(?\[([^\]]+)\]\((https?://[^)\s]+)\)\)?")


def _linkify(text: str) -> str:
    """Escape text, turning markdown links into short links without tracking parameters."""
    out, last = [], 0
    for m in _MD_LINK.finditer(text):
        out.append(escape(text[last:m.start()]))
        url = re.sub(r"[?&]utm_[^&]+", "", m.group(2))
        out.append(f'<a href="{escape(url)}" target="_blank">{escape(m.group(1))} ↗</a>')
        last = m.end()
    out.append(escape(text[last:]))
    return "".join(out)


def _dots(score) -> str:
    if score is None:
        return '<span class="mono" style="color:#8B98A9">unknown</span>'
    color = AMBER if score <= 1 else CYAN
    on = f'<span style="display:inline-block;width:10px;height:10px;background:{color};margin-right:3px"></span>' * score
    off = '<span style="display:inline-block;width:10px;height:10px;background:#232B37;margin-right:3px"></span>' * (5 - score)
    return f'{on}{off}<span class="mono" style="color:#8B98A9;font-size:12px;margin-left:6px">{score}/5</span>'


def _judge_row(name: str, mark: str, j: dict) -> str:
    ev = j.get("evidence") or []
    ev_html = "".join(f'<li>{_linkify(e)}</li>' for e in ev[:4])
    ev_block = (f'<details style="margin-top:6px"><summary class="mono" style="color:#6B7787;font-size:11px;cursor:pointer">'
                f'sources ({len(ev)}) · confidence {escape(j.get("confidence", "?"))}</summary>'
                f'<ul style="margin:6px 0 0;padding-left:18px;color:#8B98A9;font-size:12px">{ev_html}</ul></details>') if ev else ""
    return (f'<tr><td style="width:22%">{escape(name)}</td><td style="width:20%">{mark}</td>'
            f'<td><div style="color:#C9D3DE;font-size:13px;line-height:1.5">{_linkify(j.get("reason", ""))}</div>{ev_block}</td></tr>')


def _meta(td: TokenData, what: dict | None) -> str:
    if not what:
        return ""
    sample = " · fictional sample" if td.is_sample else ""
    return (f'<div class="mono" style="color:#6B7787;font-size:11px;margin-top:10px">{escape(what.get("model", "?"))}'
            f' · {escape(str(what.get("at", ""))[:16].replace("T", " "))} UTC{sample}</div>')


def foundation_panel(td: TokenData) -> str:
    """Exclusion 9 in detail: the three answers and their sources."""
    j = td.judgments
    if not j or not j.get("foundation"):
        return ""
    tag = {"pass": PASS, "fail": FAIL, "unknown": MISSING}
    rows = "".join(_judge_row(x["name"], chip(tag[x["verdict"]]), x) for x in j["foundation"])
    return STYLE + (f'<div class="dc card"><div class="label" style="margin-bottom:6px">Exclusion 9 in detail: three separate '
                    f'LLM calls, one per question</div><table><tbody>{rows}</tbody></table>{_meta(td, j)}</div>')


def quality_panel(td: TokenData, result: Result) -> str:
    j = td.judgments
    if not j or not j.get("quality"):
        return STYLE + ('<div class="dc card" style="color:#8B98A9;font-size:14px">No quality answers for this token yet. '
                        'Run the LLM pass above; until then quality counts as missing data and the token is skipped.</div>')
    q = next(c for c in result.quality if c.id == "quality")
    score = result.facts.get("quality_score")
    head = (f'<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:8px">'
            f'<div><div class="label">quality score</div>'
            f'<div class="mono" style="font-size:34px;font-weight:700;color:{COLOR[q.status]};line-height:1.1">{"—" if score is None else score}'
            f'<span style="font-size:15px;color:#6B7787">/100</span></div></div>'
            f'<div style="text-align:right">{chip(q.status)}<div class="mono" style="color:#8B98A9;font-size:12px;margin-top:6px">'
            f'needs ≥ 60 and no answer ≤ 1</div></div></div>')
    rows = "".join(_judge_row(x["name"], _dots(x.get("score")), x) for x in j["quality"])
    return STYLE + f'<div class="dc card">{head}<table><tbody>{rows}</tbody></table>{_meta(td, j)}</div>'

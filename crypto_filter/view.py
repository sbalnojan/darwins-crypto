"""HTML for the check tables, styled like the paper dummy."""

from __future__ import annotations

from html import escape

from .rules import Check, ELIGIBLE, EXCLUDED, FAIL, MISSING, NOT_ELIGIBLE, NOT_IN_V1, PASS, Result, SKIPPED

CHIP = {
    PASS: "background:#E3ECFA;color:#174EA6",
    FAIL: "background:#FCE9DA;color:#9A3D06",
    MISSING: "background:#E7E5DF;color:#45433E",
    NOT_IN_V1: "border:1px dashed #8A877F;color:#55534D",
}
LABEL = {MISSING: "MISSING → SKIP"}


def chip(status: str) -> str:
    return (f'<span style="font-family:ui-monospace,monospace;font-size:11.5px;font-weight:600;padding:3px 9px;'
            f'border-radius:999px;white-space:nowrap;{CHIP[status]}">{LABEL.get(status, status)}</span>')


def checks_table(checks: list[Check], with_threshold: bool = True) -> str:
    head = "<th>Check</th><th>Value</th>" + ("<th>Threshold</th>" if with_threshold else "") + "<th>Status</th>"
    rows = []
    for c in checks:
        name = f"{c.id} · {escape(c.name)}" if c.id.isdigit() else escape(c.name)
        notes = "".join(f'<div style="color:#6B6962;font-size:12px;margin-top:3px">{escape(n)}</div>' for n in c.notes)
        rows.append(f"<tr><td>{name}</td><td>{escape(c.value)}{notes}</td>"
                    + (f"<td>{escape(c.threshold)}</td>" if with_threshold else "") + f"<td>{chip(c.status)}</td></tr>")
    style = ("<style>.cf td,.cf th{padding:8px 10px;border-bottom:1px solid #E7E4DC;text-align:left;vertical-align:top;"
             "font-size:13.5px}.cf th{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#5F5D56}</style>")
    return style + f'<table class="cf" style="width:100%;border-collapse:collapse"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def counts(checks: list[Check]) -> str:
    n = {s: sum(c.status == s for c in checks) for s in (PASS, FAIL, MISSING, NOT_IN_V1)}
    parts = [f"{n[PASS]} pass", f"{n[FAIL]} fail"]
    if n[MISSING]:
        parts.append(f"{n[MISSING]} missing")
    if n[NOT_IN_V1]:
        parts.append(f"{n[NOT_IN_V1]} not in v1")
    return " · ".join(parts)


def verdict(result: Result) -> tuple[str, str]:
    """(callout kind, markdown) for mo.callout."""
    if result.verdict == ELIGIBLE:
        return "success", ("## Eligible on v1 checks\n\nNo exclusion failed and all four trend rules pass. "
                           "That earns a closer look and your call, not a buy. Checks marked *not in v1* haven't run yet.")
    if result.verdict == EXCLUDED:
        reasons = "\n".join(f"- {escape(r)}" for r in result.reasons)
        return "danger", (f"## Excluded until {result.until}\n\nNo consideration for 13 weeks; the clock restarts if a "
                          f"condition comes back. A great score elsewhere doesn't make up for this.\n\n{reasons}")
    if result.verdict == SKIPPED:
        reasons = "\n".join(f"- {escape(r)}" for r in result.reasons)
        return "warn", f"## Skipped: missing data\n\nMissing or ambiguous data means skip.\n\n{reasons}"
    reasons = "\n".join(f"- {escape(r)}" for r in result.reasons)
    return "neutral", (f"## Not eligible\n\nNo exclusion failed, but it doesn't show demonstrated strength yet. "
                       f"Not excluded, so you can look again next week.\n\n{reasons}")

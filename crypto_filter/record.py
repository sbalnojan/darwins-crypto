"""Save an analysis to the due-diligence log: a folder under analyses/, opened as a pull request.

One folder per save, named <date>-<symbol>-<chain>[-<time>]:

    README.md       my notes, the verdict, every check with its sentence and sources, the answers, the chat
    snapshot.json   everything the verdict was based on (meta, result, lookups, answers, sentences)
    tables/*.csv    the Dune tables as fetched
    charts/*.png    the four charts

The PR is made from a separate git worktree on a fresh branch off origin/main, so the checkout
the notebook runs in is never touched.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from . import charts, explain, lookups
from .config import ROOT
from .data import TABLES, TokenData
from .judges import quality_score
from .rules import Result

ANALYSES = "analyses"


def slug(td: TokenData, result: Result, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    chain = td.meta.get("chain", "")
    return "-".join(p for p in [result.as_of, td.symbol.lower(), chain, now.strftime("%H%M")] if p)


def _md_escape(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _chat_md(chat: list) -> str:
    out = []
    for m in chat:
        role = getattr(m, "role", None) or m.get("role")
        content = getattr(m, "content", None) if not isinstance(m, dict) else m.get("content")
        who = "**Me**" if role == "user" else "**Agent**"
        out.append(f"{who}\n\n{content}\n")
    return "\n---\n\n".join(out)


def markdown(td: TokenData, result: Result, notes: str = "", chat: list | None = None, chart_files: list[str] | None = None,
             saved_at: datetime | None = None) -> str:
    saved_at = saved_at or datetime.now(timezone.utc)
    meta = td.meta
    f = result.facts
    until = f" until {result.until}" if result.until else ""
    lines = [
        f"# {td.symbol} · {result.verdict.lower()}{until}",
        "",
        f"{meta.get('chain', '')} · `{meta.get('address', '')}` · as of {result.as_of} · "
        f"data fetched {meta.get('fetched_at', 'n/a')} · saved {saved_at:%Y-%m-%d %H:%M} UTC",
        "",
        "## My notes",
        "",
        notes.strip() or "_No notes._",
        "",
        "## Verdict",
        "",
        f"**{result.verdict}{until}.**",
        "",
    ]
    lines += [f"- {r}" for r in result.reasons] or ["- Nothing ruled it out."]
    if f.get("quality_score") is not None:
        lines += ["", f"Quality: **{f['quality_score']}/100**."]
    lines += ["", "## Exclusions", "", "| # | Exclusion | What it means here | Found | Rule | Status |", "|---|---|---|---|---|---|"]
    for c in result.checks:
        s = explain.sentence(td.explanations, c) or ""
        lines.append(f"| {c.id} | {c.name} | {_md_escape(s)} | {_md_escape(c.value)} | {_md_escape(c.threshold)} | **{c.status}** |")
    notes_rows = [(c, n) for c in result.checks for n in c.notes]
    if notes_rows:
        lines += ["", "### Notes and sources", ""]
        lines += [f"- **{c.id}** · {n}" for c, n in notes_rows]

    j = td.judgments or {}
    if j.get("foundation"):
        lines += ["", "## Exclusion 9: long-term foundation", ""]
        for a in j["foundation"]:
            lines += [f"**{a['name']}: {a.get('verdict', '?')}** ({a.get('confidence', '?')} confidence). {a.get('reason', '')}", ""]
            lines += [f"- {e}" for e in a.get("evidence", [])] + [""]
    if j.get("quality"):
        lines += ["## Quality", "", "| Question | Score | Why |", "|---|---|---|"]
        for a in j["quality"]:
            sc = a.get("score")
            lines.append(f"| {a['name']} | {sc if sc is not None else '?'}/5 | {_md_escape(a.get('reason', ''))} |")
        q = quality_score(j)
        lines += ["", f"Score {q.get('score', '?')}/100 · {q.get('status', '?')} (needs ≥ 60 and no answer ≤ 1)", ""]
        lines += ["<details><summary>Sources</summary>", ""]
        for a in j["quality"]:
            lines += [f"**{a['name']}**", ""] + [f"- {e}" for e in a.get("evidence", [])] + [""]
        lines += ["</details>", ""]
        lines += [f"_Answers by {j.get('model', '?')} at {j.get('at', '?')}; lookups by "
                  f"{(td.lookups or {}).get('model', '?')} at {(td.lookups or {}).get('at', '?')}._", ""]

    if chart_files:
        lines += ["## Charts", ""] + [f"![{Path(c).stem}](charts/{Path(c).name})" for c in chart_files] + [""]
    if chat:
        lines += ["## Chat", "", _chat_md(chat), ""]
    lines += ["---", "", "Saved from the notebook. Not investment advice."]
    return "\n".join(lines) + "\n"


def snapshot(td: TokenData, result: Result) -> dict:
    return {"meta": td.meta, "overrides": td.overrides, "result": result.to_dict(), "lookups": td.lookups,
            "judgments": td.judgments, "explanations": td.explanations,
            "lookup_values": lookups.values(td.lookups, td.overrides)}


def write(folder: Path, td: TokenData, result: Result, notes: str = "", chat: list | None = None,
          with_charts: bool = True, saved_at: datetime | None = None) -> Path:
    """Write one analysis into `folder`. Returns the folder."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "snapshot.json").write_text(json.dumps(snapshot(td, result), indent=2, default=str))
    tdir = folder / "tables"
    tdir.mkdir(exist_ok=True)
    for name in TABLES:
        src = td.folder / f"{name}.csv"
        if src.exists():
            shutil.copy(src, tdir / src.name)
    chart_files = []
    if with_charts:
        chart_files = _charts(folder / "charts", td)
    (folder / "README.md").write_text(markdown(td, result, notes, chat, chart_files, saved_at))
    return folder


def _charts(cdir: Path, td: TokenData) -> list[str]:
    try:
        import vl_convert as vlc
    except ImportError:
        return []
    cdir.mkdir(exist_ok=True)
    out = []
    for name, fn in [("price", charts.price), ("supply", charts.supply), ("holders", charts.holders), ("dex", charts.dex)]:
        try:
            spec = fn(td).properties(background="#0D1117", padding=12).to_dict()
            if spec.get("width") == "container":
                spec["width"] = 520
            # The PNG renderer doesn't have the notebook's web fonts; fall back to generic ones.
            text = json.dumps(spec)
            for font, generic in [("JetBrains Mono", "monospace"), ("Inter", "sans-serif")]:
                text = re.sub(rf'"{font}[^"]*"', f'"{generic}"', text)
            png = vlc.vegalite_to_png(json.loads(text), scale=2)
        except Exception:
            continue
        (cdir / f"{name}.png").write_bytes(png)
        out.append(f"{name}.png")
    return out


# ---- the pull request -------------------------------------------------------------------------------

def _run(cmd: list[str], cwd: Path | None = None) -> str:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"`{' '.join(cmd[:3])}…` failed: {(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout.strip()


def repo_slug(root: Path = ROOT) -> str:
    url = _run(["git", "remote", "get-url", "origin"], cwd=root)
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    if not m:
        raise RuntimeError(f"origin isn't a GitHub repo: {url}")
    return m.group(1)


def pr_body(td: TokenData, result: Result, notes: str, path: str, link: str | None = None) -> str:
    until = f" until {result.until}" if result.until else ""
    q = result.facts.get("quality_score")
    lines = [f"Due-diligence record for **{td.symbol}** ({td.meta.get('chain', '')}), as of {result.as_of}.", "",
             f"**{result.verdict}{until}**" + (f" · quality {q}/100" if q is not None else ""), ""]
    lines += [f"- {r}" for r in result.reasons]
    if notes.strip():
        lines += ["", "**My notes**", "", notes.strip()]
    lines += ["", f"Full record: [`{path}/README.md`]({link or path + '/README.md'})"]
    return "\n".join(lines) + "\n"


def open_pr(td: TokenData, result: Result, notes: str = "", chat: list | None = None, root: Path = ROOT,
            with_charts: bool = True, create_pr=None, now: datetime | None = None) -> dict:
    """Write the analysis on a new branch off origin/main, push it and open a PR. Returns {branch, path, url}."""
    now = now or datetime.now(timezone.utc)
    name = slug(td, result, now)
    branch = f"analysis/{name}"
    rel = f"{ANALYSES}/{name}"
    _run(["git", "fetch", "-q", "origin", "main"], cwd=root)
    tmp = Path(tempfile.mkdtemp(prefix="analysis-"))
    wt = tmp / "wt"
    _run(["git", "worktree", "add", "-q", "-b", branch, str(wt), "origin/main"], cwd=root)
    try:
        write(wt / rel, td, result, notes, chat, with_charts, now)
        _run(["git", "add", rel], cwd=wt)
        title = f"Analysis: {td.symbol} · {result.verdict.lower()}" + (f" until {result.until}" if result.until else "")
        _run(["git", "commit", "-q", "-m", f"{title}\n\nSaved from the notebook, as of {result.as_of}."], cwd=wt)
        _run(["git", "push", "-q", "-u", "origin", branch], cwd=wt)
        try:
            link = f"https://github.com/{repo_slug(root)}/blob/{branch}/{rel}/README.md"
        except RuntimeError:
            link = None
        body = pr_body(td, result, notes, rel, link)
        url = (create_pr or _create_pr)(root, branch, title, body)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=root, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    return {"branch": branch, "path": rel, "url": url}


def _create_pr(root: Path, branch: str, title: str, body: str) -> str:
    """Open the PR with the gh CLI if it's there, else GitHub's REST API with GITHUB_TOKEN (set in Codespaces)."""
    repo = repo_slug(root)
    if shutil.which("gh"):
        return _run(["gh", "api", f"repos/{repo}/pulls", "-f", f"title={title}", "-f", f"head={branch}",
                     "-f", "base=main", "-f", f"body={body}", "--jq", ".html_url"], cwd=root)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError(f"Pushed {branch}, but there's no gh CLI or GITHUB_TOKEN to open the PR. Open it on GitHub.")
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/pulls", method="POST",
                                 data=json.dumps({"title": title, "head": branch, "base": "main", "body": body}).encode(),
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["html_url"]

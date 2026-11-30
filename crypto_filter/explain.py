"""One plain sentence per exclusion: what the check means and what it found for this token.

Written by one LLM call after the rules have run, and cached as explanations.json. Each
sentence remembers the status and value it was written for; if the data changes, the
sentence is stale and isn't shown until it's written again.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .judges import DEFAULT_MODEL
from .rules import Result

STYLE = ("Write like a careful investor explaining his own rules to a friend: plain words, no hype, no jargon, "
         "no 'this check'. One sentence each, at most 30 words. Say what the rule protects against and what the "
         "numbers show for this token. Use the numbers given; don't add any.")


def _schema(ids: list[str]) -> dict:
    return {"type": "object", "additionalProperties": False, "required": ids,
            "properties": {i: {"type": "string"} for i in ids}}


def run(folder: Path, symbol: str, result: Result, client=None, model: str | None = None) -> dict:
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    model = model or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
    ids = [c.id for c in result.checks]
    rows = [{"id": c.id, "exclusion": c.name, "status": c.status, "found": c.value, "threshold": c.threshold,
             "notes": c.notes} for c in result.checks]
    prompt = (f"{STYLE}\n\nToken: {symbol}. These are the results of nine exclusion rules. A FAIL excludes the token; "
              f"MISSING means the data isn't there, so the token is skipped.\n\n{json.dumps(rows, indent=1)}\n\n"
              f"Return one sentence per rule id.")
    resp = client.responses.create(model=model, input=prompt, text={"format": {
        "type": "json_schema", "name": "explanations", "schema": _schema(ids), "strict": True}})
    sentences = json.loads(resp.output_text)
    out = {"model": model, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "checks": {c.id: {"status": c.status, "value": c.value, "sentence": sentences.get(c.id, "")} for c in result.checks}}
    (Path(folder) / "explanations.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def sentence(explanations: dict | None, check) -> str | None:
    """The cached sentence for a check, or None if there is none or the data has changed since."""
    e = ((explanations or {}).get("checks") or {}).get(check.id)
    if not e or e.get("status") != check.status or e.get("value") != check.value:
        return None
    return e.get("sentence")

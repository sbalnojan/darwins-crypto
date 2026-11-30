"""Facts that aren't on-chain (or not easily), looked up by an LLM with web search.

One call per fact, each with sources. Results are cached in the token folder as
lookups.json. A value filled in by hand in overrides.json always wins over a lookup.
Unknown stays unknown (null); the rules decide what that means.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from .judges import DEFAULT_MODEL

# id: (exclusion, question, JSON type of the value)
FACTS = {
    "can_freeze": ("1", "Can the token contract (or an admin) pause transfers, freeze balances or blacklist addresses?", "boolean"),
    "exploit_last_26w": ("1", "In the last 26 weeks, was there a hack or exploit that cost holders of this token money or made it hard to sell: the token contract itself, the protocol's own contracts or treasury, or a bridge that holds this token? Answer false for incidents at third parties (another bridge, a relayer, a front-end, a fork, phishing) that did not touch this token, its holders or the protocol's funds.", "boolean"),
    "unlocks_next_13w": ("3", "What fraction of the current circulating supply is scheduled to unlock (vesting, cliffs) in the next 13 weeks? "
                              "Answer as a fraction, e.g. 0.04 for 4%. 0 if fully vested.", "number"),
    "treasury_sold_13w": ("3", "What fraction of total supply did the project treasury or foundation sell in the last 13 weeks? "
                               "Answer as a fraction. 0 if there were no sales.", "number"),
    "issuance_changes_26w": ("4", "How many times did governance or the team change the token's issuance or emission schedule in the "
                                  "last 26 weeks?", "integer"),
    "control": ("6", "Who can change the token contract or mint new tokens? Answer 'none' (immutable, no minter), 'timelock' "
                     "(admin or minter behind a timelock of at least 24 hours) or 'unprotected' (admin key, multisig or minter "
                     "without such a timelock).", "string"),
    "is_stablecoin": ("6", "Is this token a stablecoin or otherwise pegged to another asset?", "boolean"),
    "is_wrapped": ("6", "Is this token a wrapped or bridged version of a token native to another chain?", "boolean"),
    "annual_fees_usd": ("5", "What were the protocol's total fees (paid by users) over the last 12 months, in USD?", "number"),
    "holder_yield": ("7", "Apart from burns, what fraction of supply per year flows back to holders of this token (fee sharing, "
                          "buybacks paid to holders, staking rewards paid from fees rather than new tokens)? Answer as a fraction; "
                          "0 if none.", "number"),
}


def _schema(kind: str) -> dict:
    value = {"type": [kind, "null"]}
    if kind == "string":
        value = {"type": ["string", "null"], "enum": ["none", "timelock", "unprotected", None]}
    return {"type": "object", "additionalProperties": False, "required": ["value", "sources", "note"],
            "properties": {"value": value, "sources": {"type": "array", "items": {"type": "string"}}, "note": {"type": "string"}}}


def lookup_one(client, model: str, fid: str, meta: dict) -> dict:
    exclusion, question, kind = FACTS[fid]
    prompt = (f"Look up one fact about a crypto token. Token: {meta.get('symbol')} on {meta.get('chain')}, contract "
              f"{meta.get('address')}. Today is {datetime.now(timezone.utc).date()}.\n\nQuestion: {question}\n\n"
              f"Search the web. Answer with null if you can't find a reliable answer; never guess. Give the sources "
              f"(URLs) you used and a one-sentence note with the key detail and its date.")
    req = {"model": model, "input": prompt, "tools": [{"type": "web_search"}],
           "text": {"format": {"type": "json_schema", "name": f"fact_{fid}", "schema": _schema(kind), "strict": True}}}
    try:
        resp = client.responses.create(**req)
    except Exception:
        req.pop("tools")
        resp = client.responses.create(**req)
    return {"exclusion": exclusion, **json.loads(resp.output_text)}


def run(folder: Path, meta: dict, client=None, model: str | None = None) -> dict:
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    model = model or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
    ids = list(FACTS)
    with ThreadPoolExecutor(max_workers=len(ids)) as pool:
        results = list(pool.map(lambda f: lookup_one(client, model, f, meta), ids))
    out = {"model": model, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "facts": dict(zip(ids, results))}
    (Path(folder) / "lookups.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def values(lookups: dict | None, overrides: dict) -> dict:
    """Looked-up values with hand-filled overrides on top. Unknown (null) lookups are left out."""
    v = {k: f["value"] for k, f in ((lookups or {}).get("facts") or {}).items() if f.get("value") is not None}
    v.update({k: x for k, x in overrides.items() if x is not None})
    return v


def source(lookups: dict | None, overrides: dict, fid: str) -> str:
    """Where a value came from, for the table: 'by hand', 'web lookup' or ''."""
    if overrides.get(fid) is not None:
        return "by hand"
    f = ((lookups or {}).get("facts") or {}).get(fid)
    return "web lookup" if f and f.get("value") is not None else ""

"""LLM judges for the parts of the philosophy that numbers can't settle.

Each criterion is judged by its own LLM call with its own rubric, so no single answer
colours the others. Results are cached in the token folder as judgments.json; the rules
read that file and never call a model themselves.

- Foundation (exclusion 9): is there a clear long-term basis behind the token: the idea,
  the people, the organisation? Each is judged pass / fail / unknown. Any fail excludes;
  any unknown means missing data, so the token is skipped.
- Quality (Level 2): Prasad's quality, adapted to tokens. Six criteria, each scored 0–5;
  they're assembled into one score out of 100.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_MODEL = "gpt-6.2-sol"

FOUNDATION = [
    {"id": "idea", "name": "Foundational idea",
     "question": "Is there a clear, durable foundational idea behind this token: a real problem it exists to solve, "
                 "one that would still matter in ten years, and that the token is genuinely needed for?",
     "fail_if": "it's a meme, a copy of something else, a narrative chasing the moment, or the token isn't needed for the product."},
    {"id": "people", "name": "People",
     "question": "Are there identifiable, accountable people behind it with a long-term commitment and a track record of "
                 "building, not just launching?",
     "fail_if": "the team is anonymous with no track record, has walked away, or has a history of abandoned or harmful projects."},
    {"id": "organisation", "name": "Organisation",
     "question": "Is there a durable organisation behind it (company, foundation, DAO with real operations) with the "
                 "structure and funding to keep going for years?",
     "fail_if": "there's no organisation, it's winding down, or it depends on one short-lived source of money."},
]

QUALITY = [
    {"id": "advantage", "name": "Durable advantage",
     "question": "Does it have an advantage competitors can't easily copy: network effects, liquidity, integrations, brand, "
                 "switching costs?",
     "anchors": "0 = none, a fork could replace it tomorrow · 3 = real but contested · 5 = dominant and self-reinforcing for years"},
    {"id": "economics", "name": "Real economics",
     "question": "Does it earn real money from real users (fees, revenue) rather than living on token emissions? This is "
                 "the token-world version of a high return on capital.",
     "anchors": "0 = no revenue, all incentives · 3 = real fees, but small next to emissions or not reaching holders · "
                "5 = large, recurring fees that clearly exceed emissions"},
    {"id": "no_debt", "name": "No leverage",
     "question": "Is it financially robust: no reliance on borrowing, leverage or recursive collateral loops; a treasury "
                 "that can fund years of work without selling the token in a crisis?",
     "anchors": "0 = depends on leverage or constant token sales · 3 = some dependence · 5 = no debt, long runway in non-native assets"},
    {"id": "stewards", "name": "Aligned, honest stewards",
     "question": "Are the people in control honest and aligned with holders: no history of misleading users, insider dumping, "
                 "or governance used against holders?",
     "anchors": "0 = known misconduct · 3 = no red flags, little evidence either way · 5 = long, clean, holder-aligned record"},
    {"id": "slow_change", "name": "Slow-changing core",
     "question": "Has the core product stayed recognisably the same over years, rather than pivoting with each narrative? "
                 "Prasad prefers businesses in slow-changing industries.",
     "anchors": "0 = constant pivots · 3 = some reinvention · 5 = same core purpose for many years"},
    {"id": "spread", "name": "Spread-out dependencies",
     "question": "Are its users, revenue and critical dependencies spread out, rather than resting on one partner, one chain, "
                 "one whale or one subsidy?",
     "anchors": "0 = one point of failure · 3 = a few concentrations · 5 = broad and diversified"},
]

QUALITY_PASS = 60  # out of 100
WEAK_LINK = 1  # any single criterion at or below this fails quality: robustness at every level, not on average
MAX_UNKNOWN = 1  # more unknowns than this means the score is missing data


def _schema(kind: str) -> dict:
    if kind == "foundation":
        verdict = {"type": "string", "enum": ["pass", "fail", "unknown"]}
        props = {"verdict": verdict}
    else:
        props = {"score": {"type": ["integer", "null"], "minimum": 0, "maximum": 5}}
    props.update({"reason": {"type": "string"}, "evidence": {"type": "array", "items": {"type": "string"}},
                  "confidence": {"type": "string", "enum": ["low", "medium", "high"]}})
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def _prompt(kind: str, c: dict, meta: dict, facts: dict) -> str:
    known = {k: v for k, v in facts.items() if not isinstance(v, (dict, list))}
    head = (f"You judge one criterion for one crypto token, for an investor who follows Pulak Prasad's "
            f"'What I Learned About Investing from Darwin': avoid big risks, buy high quality at a fair price. "
            f"Be strict: when in doubt, the token has to earn it.\n\n"
            f"Token: {meta.get('symbol')} on {meta.get('chain')}, contract {meta.get('address')}.\n"
            f"On-chain facts from Dune (computed by the screen): {json.dumps(known, default=str)}\n\n"
            f"Criterion: {c['name']}\n{c['question']}\n")
    if kind == "foundation":
        tail = (f"Answer 'fail' if {c['fail_if']} Answer 'unknown' if you can't tell with reasonable confidence; "
                f"never guess 'pass'.")
    else:
        tail = (f"Score 0–5. Anchors: {c['anchors']}. Use null if you can't tell with reasonable confidence; "
                f"never guess a score.")
    return head + tail + (" Give one or two sentences of reasoning and the concrete evidence you relied on "
                          "(facts, sources, events with dates).")


def judge_one(client, model: str, kind: str, c: dict, meta: dict, facts: dict, web_search: bool) -> dict:
    req = {"model": model, "input": _prompt(kind, c, meta, facts),
           "text": {"format": {"type": "json_schema", "name": f"judge_{c['id']}", "schema": _schema(kind), "strict": True}}}
    if web_search:
        req["tools"] = [{"type": "web_search"}]
    try:
        resp = client.responses.create(**req)
    except Exception:
        if not web_search:
            raise
        req.pop("tools")
        resp = client.responses.create(**req)
    out = json.loads(resp.output_text)
    return {"id": c["id"], "name": c["name"], **out}


def run(folder: Path, meta: dict, facts: dict, client=None, model: str | None = None, web_search: bool | None = None) -> dict:
    """Run every judge (one call each, in parallel) and cache the result in the token folder."""
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    model = model or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
    if web_search is None:
        web_search = os.environ.get("JUDGE_WEB_SEARCH", "1") != "0"
    jobs = [("foundation", c) for c in FOUNDATION] + [("quality", c) for c in QUALITY]
    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        results = list(pool.map(lambda j: judge_one(client, model, j[0], j[1], meta, facts, web_search), jobs))
    out = {"model": model, "web_search": web_search, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "foundation": results[:len(FOUNDATION)], "quality": results[len(FOUNDATION):]}
    (Path(folder) / "judgments.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def quality_score(judgments: dict | None) -> dict:
    """Assemble the six scores into one. Returns status PASS / FAIL / MISSING plus the parts."""
    if not judgments or not judgments.get("quality"):
        return {"status": "MISSING", "score": None, "why": "LLM judges haven't run for this token yet."}
    q = judgments["quality"]
    known = [j for j in q if j.get("score") is not None]
    unknown = [j["name"] for j in q if j.get("score") is None]
    if len(unknown) > MAX_UNKNOWN:
        return {"status": "MISSING", "score": None, "why": f"Too little known about: {', '.join(unknown)}."}
    score = round(sum(j["score"] for j in known) / (5 * len(known)) * 100)
    weak = [j["name"] for j in known if j["score"] <= WEAK_LINK]
    if weak:
        return {"status": "FAIL", "score": score, "why": f"Weak link: {', '.join(weak)}."}
    if score < QUALITY_PASS:
        return {"status": "FAIL", "score": score, "why": f"Score {score} is below {QUALITY_PASS}."}
    return {"status": "PASS", "score": score, "why": f"Score {score}, no weak link."}

"""The chat agent at the bottom of the notebook.

It knows the philosophy, the rules, this token's verdict and every number behind it,
and it can look at the cached tables or run new Dune queries. It never changes a verdict.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

from . import catalog, dune
from .config import DOCS
from .data import TokenData, list_tokens, load_token
from .rules import Result, evaluate

DEFAULT_MODEL = "gpt-6.2-sol"
MAX_TOOL_ROUNDS = 6

TOOLS = [
    {"type": "function", "function": {
        "name": "get_table",
        "description": "Read one of this token's cached tables (Dune query results) as CSV.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "Table name from the list in the system prompt."},
            "last_rows": {"type": "integer", "description": "How many of the last rows to return (default 60)."}},
            "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "search_dune_tables",
        "description": "Search a short catalog of Dune tables and their columns before writing SQL.",
        "parameters": {"type": "object", "properties": {"term": {"type": "string"}}, "required": ["term"]}}},
    {"type": "function", "function": {
        "name": "run_dune_query",
        "description": "Run a DuneSQL query and get up to 50 rows back. Costs Dune credits; always filter on "
                       "blockchain and a time range. The result is cached as a new table for this token.",
        "parameters": {"type": "object", "properties": {
            "sql": {"type": "string"},
            "purpose": {"type": "string", "description": "One line: what question this answers."}},
            "required": ["sql", "purpose"]}}},
    {"type": "function", "function": {
        "name": "compare_tokens",
        "description": "Verdicts and key numbers for every token analyzed so far (samples and cached).",
        "parameters": {"type": "object", "properties": {}}}},
]

GUARDRAILS = """\
How you work:
- You talk to the person whose philosophy this is. Speak plainly, in short paragraphs. Use "I" for their rules only when quoting them.
- The verdict comes from the rules engine plus the cached LLM judges (foundation and quality). Never change it, never argue for a token the rules excluded, never suggest loosening a threshold to let a token through. You may point out where a rule looks wrong, as a question for them to decide.
- Every number you state must come from the analysis facts, a cached table, the judges, or a query you ran. Say which (e.g. "from dex_weekly", "from the query I just ran"). If you don't have a number, say so; never estimate one.
- Prefer cached tables. Run a Dune query only when the question needs new data, and keep it cheap: filter on blockchain and a time range, aggregate in SQL, return few rows.
- For tokens marked as samples, the data is fictional: say so if it matters, and don't run Dune queries for them.
- This is a screening tool for their own judgment, not investment advice.
"""


def _doc(name: str) -> str:
    p = DOCS / name
    return p.read_text() if p.exists() else ""


def system_prompt(td: TokenData, result: Result) -> str:
    tables = []
    for name, df in td.tables.items():
        if df is not None:
            tables.append(f"- {name}: {len(df)} rows; columns {', '.join(map(str, df.columns))}")
    analysis = result.to_dict()
    return "\n\n".join([
        "You are the analysis agent at the bottom of a notebook that screens one crypto token at a time.",
        GUARDRAILS,
        "## The philosophy\n" + _doc("philosophy.md"),
        "## The rules\n" + _doc("rules.md"),
        "## This token\n" + json.dumps({**td.meta, "overrides_filled_by_hand": td.overrides}, indent=2),
        "## The analysis (verdict, checks, and every number they use)\n" + json.dumps(analysis, indent=2, default=str),
        "## What the LLM judges said (cached; cite them as 'the judges')\n" + json.dumps(td.judgments, indent=2, default=str),
        "## Cached tables you can read with get_table\n" + "\n".join(tables),
        f"Dune key available: {dune.has_key()}. Sample token: {td.is_sample}.",
    ])


class Agent:
    def __init__(self, folder: Path, client=None, model: str | None = None, credit_budget: float | None = None):
        self.folder = Path(folder)
        self.client = client
        self.model = model or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
        self.credit_budget = credit_budget if credit_budget is not None else float(os.environ.get("AGENT_CREDIT_BUDGET", 50))
        self.credits_spent = 0.0
        self.trace: list[dict] = []
        self._first: int | None = None

    # tools --------------------------------------------------------------
    def _td(self) -> TokenData:
        return load_token(self.folder)

    def tool_get_table(self, name: str, last_rows: int = 60) -> str:
        df = self._td().table(name)
        if df is None:
            return json.dumps({"error": f"No table named {name}."})
        return df.tail(int(last_rows)).to_csv(index=False)

    def tool_search_dune_tables(self, term: str) -> str:
        return json.dumps(catalog.search(term), indent=1)

    def tool_run_dune_query(self, sql: str, purpose: str) -> str:
        td = self._td()
        if td.is_sample:
            return json.dumps({"error": "This is a fictional sample token; there is nothing on Dune to query."})
        if self.credits_spent >= self.credit_budget:
            return json.dumps({"error": f"Credit budget for this chat ({self.credit_budget:g}) is used up. "
                                        "Ask the person whether to raise AGENT_CREDIT_BUDGET."})
        try:
            df, credits = dune.run_sql(sql, label=f"agent: {purpose[:60]}")
        except dune.DuneOffline as e:
            return json.dumps({"error": str(e)})
        except Exception as e:  # SQL errors go back to the model so it can fix the query
            return json.dumps({"error": f"{type(e).__name__}: {e}"})
        self.credits_spent += credits or 0
        path = dune.cache_agent_result(self.folder, sql, df)
        return json.dumps({"cached_as": path.stem, "credits": credits, "rows": len(df),
                           "data": df.head(50).to_csv(index=False)})

    def tool_compare_tokens(self) -> str:
        rows = []
        for label, folder in list_tokens().items():
            r = evaluate(load_token(folder))
            f = r.facts
            rows.append({"token": label, "verdict": r.verdict, "quality_score": f.get("quality_score"), "ret_52w": f.get("ret_52w"),
                         "cost_gap": f.get("cost_gap"), "top10_share": f.get("top10_share")})
        return pd.DataFrame(rows).to_csv(index=False)

    def call_tool(self, name: str, args: dict) -> str:
        fn = getattr(self, f"tool_{name}", None)
        if fn is None:
            return json.dumps({"error": f"Unknown tool {name}."})
        return fn(**args)

    # chat ---------------------------------------------------------------
    def _client(self):
        if self.client is None:
            if not os.environ.get("OPENAI_API_KEY"):
                raise RuntimeError("OPENAI_API_KEY is not set.")
            from openai import OpenAI
            self.client = OpenAI()
        return self.client

    def stream(self, history: list[dict]):
        """Tool loop on OpenAI's Responses API.

        Yields ("step", text) for each tool call while it works, then ("answer", text) once.
        Streaming the steps keeps the chat responsive (and the connection alive) during long Dune queries.
        """
        td = self._td()
        result = evaluate(td)
        instructions = system_prompt(td, result)
        client = self._client()
        tools = [{"type": "function", "name": t["function"]["name"], "description": t["function"]["description"],
                  "parameters": t["function"]["parameters"], "strict": False} for t in TOOLS]
        steps = []
        resp = client.responses.create(model=self.model, instructions=instructions, input=history, tools=tools)
        for _ in range(MAX_TOOL_ROUNDS):
            calls = [o for o in resp.output if getattr(o, "type", None) == "function_call"]
            if not calls:
                yield "answer", _with_trace(resp.output_text or "", steps)
                return
            outputs = []
            for c in calls:
                args = json.loads(c.arguments or "{}")
                yield "step", _step(c.name, args)
                out = self.call_tool(c.name, args)
                steps.append({"tool": c.name, "args": args, "result": out[:300]})
                self.trace.append(steps[-1])
                outputs.append({"type": "function_call_output", "call_id": c.call_id, "output": out})
            resp = client.responses.create(model=self.model, instructions=instructions, previous_response_id=resp.id,
                                           input=outputs, tools=tools)
        yield "answer", _with_trace("I stopped after several tool calls without a final answer. Try a narrower question.", steps)

    def reply(self, history: list[dict]) -> str:
        """The final answer only (used by tests and scripts)."""
        return next(text for kind, text in self.stream(history) if kind == "answer")

    def __call__(self, messages, config=None):
        """marimo's chat appends every yielded chunk, so this yields only new text: one line per tool call, then the answer."""
        msgs = [m for m in messages if m.role in ("user", "assistant")]
        # The chat UI keeps its history when you switch tokens. This agent only sees what was
        # said since it took over, so earlier talk about another token can't leak in.
        if self._first is None:
            self._first = max(len(msgs) - 1, 0)
        history = [{"role": m.role, "content": str(m.content)} for m in msgs[self._first:]]
        stepped = False
        try:
            for kind, text in self.stream(history):
                if kind == "step":
                    stepped = True
                    yield f"_{text}_  \n"
                else:
                    yield ("\n" if stepped else "") + text
        except Exception as e:
            yield ("\n\n" if stepped else "") + f"**The agent couldn't answer:** {type(e).__name__}: {e}"


def _step(name: str, args: dict) -> str:
    if name == "run_dune_query":
        return f"Running a Dune query: {args.get('purpose', '')}"
    if name == "get_table":
        return f"Reading the cached {args.get('name', args.get('table', ''))} table".replace("  ", " ")
    return {"search_dune_tables": f"Looking up Dune tables for “{args.get('term', '')}”",
            "compare_tokens": "Comparing the tokens I've looked at"}.get(name, name)


def _with_trace(text: str, steps: list[dict]) -> str:
    if not steps:
        return text
    lines = []
    for s in steps:
        if s["tool"] == "run_dune_query":
            res = s["result"]
            lines.append(f"- `run_dune_query` · {s['args'].get('purpose', '')}\n\n```sql\n{s['args'].get('sql', '')}\n```\n"
                         f"  → {res[:160]}")
        else:
            lines.append(f"- `{s['tool']}` {json.dumps(s['args'])}")
    return text + "\n\n<details><summary>Tools used (" + str(len(steps)) + ")</summary>\n\n" + "\n".join(lines) + "\n\n</details>"

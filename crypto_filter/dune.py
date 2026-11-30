"""Running the queries in queries/ against Dune and caching the results.

Without DUNE_API_KEY everything works from the cache and the samples (offline mode).
Every execution's credit cost is appended to data/credits.csv.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .config import DATA, QUERIES
from .data import TABLES, normalize_dates, token_folder

CREDITS_CSV = DATA / "credits.csv"
SUPPORTED_CHAINS = ["ethereum", "base", "arbitrum", "optimism", "polygon", "bnb"]


class DuneOffline(RuntimeError):
    pass


def has_key() -> bool:
    return bool(os.environ.get("DUNE_API_KEY"))


def render(name: str, chain: str, address: str) -> str:
    sql = (QUERIES / f"{name}.sql").read_text()
    return sql.replace("{{chain}}", chain.lower()).replace("{{token_address}}", address.lower())


def _log_credits(label: str, credits: float | None, rows: int, seconds: float) -> None:
    line = pd.DataFrame([{"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "query": label,
                          "credits": credits, "rows": rows, "seconds": round(seconds, 1)}])
    line.to_csv(CREDITS_CSV, mode="a", header=not CREDITS_CSV.exists(), index=False)


def run_sql(sql: str, label: str = "ad hoc", performance: str = "medium") -> tuple[pd.DataFrame, float | None]:
    """Run SQL through Dune's /sql/execute endpoint. Returns (rows, credits used)."""
    if not has_key():
        raise DuneOffline("DUNE_API_KEY is not set, so the notebook is in offline mode.")
    from dune_client.client import DuneClient
    from dune_client.models import ExecutionState

    client = DuneClient(api_key=os.environ["DUNE_API_KEY"])
    t0 = time.time()
    job = client.execute_sql(query_sql=sql, performance=performance).execution_id
    status = client.get_execution_status(job)
    while status.state not in ExecutionState.terminal_states():
        time.sleep(2)
        status = client.get_execution_status(job)
    if status.state not in (ExecutionState.COMPLETED, ExecutionState.PARTIAL):
        msg = status.error.message if status.error else status.state.value
        _log_credits(label + " (failed)", status.execution_cost_credits, 0, time.time() - t0)
        raise RuntimeError(f"Dune query failed: {msg}")
    res = client.get_execution_results(job)
    rows = res.get_rows() if res.result else []
    while res.next_uri:
        res = client.get_execution_results(job, offset=res.next_offset)
        rows += res.get_rows()
    cols = res.result.metadata.column_names if res.result and res.result.metadata else None
    df = normalize_dates(pd.DataFrame(rows, columns=cols) if cols else pd.DataFrame(rows))
    _log_credits(label, status.execution_cost_credits, len(df), time.time() - t0)
    return df, status.execution_cost_credits


def fetch_token(chain: str, address: str, symbol: str | None = None, only: list[str] | None = None) -> dict[str, float | None]:
    """Run every standard query for one token and cache the CSVs. Returns credits per query."""
    folder = token_folder(chain, address)
    folder.mkdir(parents=True, exist_ok=True)
    meta_path = folder / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    meta.update({"chain": chain.lower(), "address": address.lower(), "sample": False,
                 "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    if symbol:
        meta["symbol"] = symbol
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    ov = folder / "overrides.json"
    if not ov.exists():
        ov.write_text(json.dumps({"_note": "Values filled in here override the web lookups, e.g. \"control\": \"timelock\"."}, indent=2) + "\n")
    spent: dict[str, float | None] = {}
    for name in only or TABLES:
        df, credits = run_sql(render(name, chain, address), label=f"{name} {chain}:{address[:10]}")
        df.to_csv(folder / f"{name}.csv", index=False)
        spent[name] = credits
    return spent


def cache_agent_result(folder: Path, sql: str, df: pd.DataFrame) -> Path:
    h = hashlib.sha1(sql.encode()).hexdigest()[:8]
    p = Path(folder) / f"agent_{h}.csv"
    df.to_csv(p, index=False)
    (Path(folder) / f"agent_{h}.sql").write_text(sql)
    return p


def credits_log() -> pd.DataFrame:
    return pd.read_csv(CREDITS_CSV) if CREDITS_CSV.exists() else pd.DataFrame(columns=["at", "query", "credits", "rows", "seconds"])

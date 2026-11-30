"""Loading one token's data from a folder of cached query results.

A token folder holds one CSV per query (named after the files in queries/),
plus meta.json and an optional overrides.json for facts filled in by hand.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from .config import CACHE, SAMPLES

TABLES = ["price_weekly", "supply_weekly", "dex_weekly", "dex_daily_30d", "holders_top", "contract_events"]


@dataclass
class TokenData:
    folder: Path
    meta: dict
    overrides: dict
    tables: dict[str, pd.DataFrame | None] = field(default_factory=dict)
    judgments: dict | None = None  # cached LLM judges, see judges.py
    lookups: dict | None = None  # cached web lookups, see lookups.py
    explanations: dict | None = None  # cached plain-language sentences, see explain.py

    @property
    def symbol(self) -> str:
        return self.meta.get("symbol", self.folder.name)

    @property
    def is_sample(self) -> bool:
        return bool(self.meta.get("sample"))

    def table(self, name: str) -> pd.DataFrame | None:
        return self.tables.get(name)


def load_token(folder: Path) -> TokenData:
    folder = Path(folder)
    meta = json.loads((folder / "meta.json").read_text()) if (folder / "meta.json").exists() else {}
    ov_path = folder / "overrides.json"
    overrides = json.loads(ov_path.read_text()) if ov_path.exists() else {}
    tables: dict[str, pd.DataFrame | None] = {}
    for name in TABLES:
        p = folder / f"{name}.csv"
        tables[name] = _read(p, EMPTY_COLUMNS.get(name)) if p.exists() else None
    for extra in sorted(folder.glob("agent_*.csv")):
        tables[extra.stem] = _read(extra)
    def _json(name: str) -> dict | None:
        f = folder / name
        return json.loads(f.read_text()) if f.exists() else None

    overrides = {k: v for k, v in overrides.items() if not k.startswith("_")}
    return TokenData(folder=folder, meta=meta, overrides=overrides, tables=tables, judgments=_json("judgments.json"),
                     lookups=_json("lookups.json"), explanations=_json("explanations.json"))


# Columns for queries that can legitimately return no rows (e.g. a token that never paused anyone).
EMPTY_COLUMNS = {"contract_events": ["event", "n"]}


def _read(path: Path, empty_columns: list[str] | None = None) -> pd.DataFrame:
    """Read a cached CSV. An empty result is an empty table, not missing data."""
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=empty_columns or [])
    return normalize_dates(df)


def normalize_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Dune returns '2025-10-06 00:00:00.000 UTC' for timestamps and '2025-10-06' for dates; keep the date."""
    for col in ("week", "day"):
        if col in df.columns:
            df[col] = df[col].astype(str).str[:10]
    return df


def token_folder(chain: str, address: str) -> Path:
    return CACHE / f"{chain.lower()}_{address.lower()}"


def list_tokens() -> dict[str, Path]:
    """Label → folder, samples first, then tokens fetched from Dune."""
    out: dict[str, Path] = {}
    for base, tag in ((SAMPLES, "sample"), (CACHE, "cached")):
        if not base.exists():
            continue
        for f in sorted(p for p in base.iterdir() if (p / "meta.json").exists()):
            meta = json.loads((f / "meta.json").read_text())
            label = f"{meta.get('symbol', f.name)} · {meta.get('chain', '?')} · {tag}"
            out[label] = f
    return out

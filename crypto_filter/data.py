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
        tables[name] = pd.read_csv(p) if p.exists() else None
    for extra in sorted(folder.glob("agent_*.csv")):
        tables[extra.stem] = pd.read_csv(extra)
    return TokenData(folder=folder, meta=meta, overrides=overrides, tables=tables)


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

"""A small CSV record of tokens currently excluded, and until when."""

from __future__ import annotations

from datetime import date

import pandas as pd

from .config import EXCLUSIONS_CSV

EXCL_COLS = ["token", "chain", "address", "excluded_on", "until", "reasons"]


def _read(path, cols) -> pd.DataFrame:
    if path.exists() and path.stat().st_size > 0:
        return pd.read_csv(path, dtype=str).reindex(columns=cols)
    return pd.DataFrame(columns=cols)


def active_exclusion(address: str, today: date | None = None) -> dict | None:
    today = (today or date.today()).isoformat()
    df = _read(EXCLUSIONS_CSV, EXCL_COLS)
    hit = df[(df["address"].str.lower() == address.lower()) & (df["until"] > today)]
    return None if hit.empty else hit.iloc[-1].to_dict()


def record_exclusion(token: str, chain: str, address: str, excluded_on: str, until: str, reasons: list[str]) -> None:
    """One row per token. A new failure restarts the 13-week clock."""
    df = _read(EXCLUSIONS_CSV, EXCL_COLS)
    df = df[df["address"].str.lower() != address.lower()]
    row = {"token": token, "chain": chain, "address": address, "excluded_on": excluded_on, "until": until,
           "reasons": " | ".join(reasons)}
    pd.concat([df, pd.DataFrame([row])], ignore_index=True).to_csv(EXCLUSIONS_CSV, index=False)

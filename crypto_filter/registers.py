"""Two small CSV records: tokens currently excluded, and my own probability calls."""

from __future__ import annotations

from datetime import date

import pandas as pd

from .config import CALLS_CSV, EXCLUSIONS_CSV

EXCL_COLS = ["token", "chain", "address", "excluded_on", "until", "reasons"]
CALL_COLS = ["token", "chain", "address", "made_on", "probability", "claim", "check_on", "price_at_call", "price_at_check", "outcome"]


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


def calls() -> pd.DataFrame:
    return _read(CALLS_CSV, CALL_COLS)


def save_call(token: str, chain: str, address: str, probability: float, check_on: str, price: float | None) -> None:
    df = calls()
    row = {"token": token, "chain": chain, "address": address, "made_on": date.today().isoformat(),
           "probability": f"{probability:.2f}", "claim": "price higher in USD", "check_on": check_on,
           "price_at_call": "" if price is None else f"{price:.6g}", "price_at_check": "", "outcome": ""}
    pd.concat([df, pd.DataFrame([row])], ignore_index=True).to_csv(CALLS_CSV, index=False)


def brier(df: pd.DataFrame) -> float | None:
    done = df[df["outcome"].isin(["1", "0"])]
    if done.empty:
        return None
    return float(((done["probability"].astype(float) - done["outcome"].astype(float)) ** 2).mean())

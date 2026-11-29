"""Thresholds and paths. Thresholds mirror docs/rules.md and are drafts."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
QUERIES = ROOT / "queries"
DATA = ROOT / "data"
SAMPLES = DATA / "samples"
CACHE = DATA / "cache"
EXCLUSIONS_CSV = DATA / "exclusions.csv"
CALLS_CSV = DATA / "calls.csv"

EXCLUSION_WEEKS = 13

T = {
    # 2 · structural downtrend
    "history_weeks": 52,
    "ma_long_weeks": 40,
    # 3 · dilution overhang (v2)
    "unlock_13w_max": 0.10,
    # 4 · erratic supply policy
    "jump_week_min": 0.01,  # a week whose mint/burn is > 1% of supply counts as unscheduled
    "unscheduled_26w_max": 0.05,
    "vol_window_weeks": 4,
    "vol_spike_max": 2.0,
    # 5 · overheated
    "cost_gap_max": 0.75,
    # 6 · pegs and control
    "top10_max": 0.40,
    # 8 · liquidity
    "dex_volume_min": 1_000_000,
    "unique_traders_min": 500,
    # level 2
    "ma_short_weeks": 13,
}

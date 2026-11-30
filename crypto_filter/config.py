"""Thresholds and paths. Thresholds mirror docs/rules.md and are drafts."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
QUERIES = ROOT / "queries"
DATA = ROOT / "data"
SAMPLES = DATA / "samples"
CACHE = DATA / "cache"
EXCLUSIONS_CSV = DATA / "exclusions.csv"

EXCLUSION_WEEKS = 13

T = {
    # 2 · no turnarounds (structural downtrend)
    "history_weeks": 52,
    "ma_long_weeks": 40,
    # 3 · dilution overhang
    "unlock_13w_max": 0.10,
    "treasury_sold_13w_max": 0.02,
    # 4 · erratic supply policy
    "jump_week_min": 0.01,  # a week whose mint/burn is > 1% of supply counts as unscheduled
    "unscheduled_26w_max": 0.05,
    "issuance_changes_max": 2,  # this many changes in 26 weeks fails
    # 5 · overheated
    "cost_gap_max": 0.75,
    # 6 · pegs and control
    "top10_max": 0.40,
    # 7 · net dilution
    "net_dilution_max": 0.10,
    # 8 · liquidity
    "dex_volume_min": 1_000_000,
    "unique_traders_min": 500,
}

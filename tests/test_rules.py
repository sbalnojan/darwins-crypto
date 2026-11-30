from datetime import date

import pandas as pd

from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token
from crypto_filter.rules import ELIGIBLE, EXCLUDED, FAIL, MISSING, NOT_ELIGIBLE, PASS, SKIPPED, evaluate

TODAY = date(2026, 11, 29)


def status(result, cid):
    return next(c.status for c in result.checks + result.quality if c.id == cid)


def test_ammx_is_eligible():
    r = evaluate(load_token(SAMPLES / "AMMX"), TODAY)
    assert r.verdict == ELIGIBLE
    assert all(status(r, i) == PASS for i in "124568")


def test_newt_is_excluded_for_13_weeks():
    r = evaluate(load_token(SAMPLES / "NEWT"), TODAY)
    assert r.verdict == EXCLUDED
    assert r.until == "2027-02-28"
    assert status(r, "2") == MISSING  # 21 weeks of history
    assert {c.id for c in r.checks if c.status == FAIL} == {"3", "4", "5", "6", "9"}


def test_slowx_passes_exclusions_but_not_quality():
    r = evaluate(load_token(SAMPLES / "SLOWX"), TODAY)
    assert r.verdict == NOT_ELIGIBLE
    assert status(r, "economics") == FAIL  # a weak link sinks quality even with a decent average
    assert status(r, "quality") == FAIL


def test_ammx_quality_score():
    r = evaluate(load_token(SAMPLES / "AMMX"), TODAY)
    assert r.facts["quality_score"] == 73 and status(r, "quality") == PASS


def test_no_judgments_means_skip():
    td = load_token(SAMPLES / "AMMX")
    td.judgments = None
    r = evaluate(td, TODAY)
    assert status(r, "9") == MISSING and r.verdict == SKIPPED


def test_unknown_foundation_means_skip():
    td = load_token(SAMPLES / "AMMX")
    td.judgments["foundation"][1]["verdict"] = "unknown"
    assert evaluate(td, TODAY).verdict == SKIPPED


def test_missing_data_means_skip(tmp_path):
    td = load_token(SAMPLES / "AMMX")
    td.tables["holders_top"] = None
    assert evaluate(td, TODAY).verdict == SKIPPED


def test_a_fail_beats_a_great_score():
    td = load_token(SAMPLES / "AMMX")
    td.overrides["is_wrapped"] = True
    r = evaluate(td, TODAY)
    assert r.verdict == EXCLUDED and status(r, "6") == FAIL


def test_downtrend_excludes():
    td = load_token(SAMPLES / "AMMX")
    df = td.tables["price_weekly"].copy()
    df["price_usd"] = list(reversed(df["price_usd"].tolist()))
    td.tables["price_weekly"] = df
    r = evaluate(td, TODAY)
    assert status(r, "2") == FAIL and r.verdict == EXCLUDED


def test_pause_events_exclude():
    td = load_token(SAMPLES / "AMMX")
    td.tables["contract_events"] = pd.DataFrame([{"event": "Paused(address)", "n": 2}])
    assert status(evaluate(td, TODAY), "1") == FAIL


def _real_shaped_token(tmp_path):
    """Shaped like real Dune output: sparse supply, timestamp weeks, empty events file, a burn address holder."""
    import json
    import shutil
    d = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", d)
    meta = json.loads((d / "meta.json").read_text())
    meta["sample"] = False
    (d / "meta.json").write_text(json.dumps(meta))
    (d / "contract_events.csv").write_text("")  # Dune returned no rows and no columns
    p = pd.read_csv(d / "price_weekly.csv")
    p["week"] = p["week"] + " 00:00:00.000 UTC"
    p.to_csv(d / "price_weekly.csv", index=False)
    weeks = p["week"].str[:10].tolist()
    pd.DataFrame([
        {"week": weeks[0], "minted": 1_000_000.0, "burned": 0.0, "supply": 1_000_000.0},
        {"week": weeks[-10], "minted": 0.0, "burned": 100_000.0, "supply": 900_000.0},  # a 10% burn 10 weeks ago
    ]).to_csv(d / "supply_weekly.csv", index=False)
    h = pd.read_csv(d / "holders_top.csv")
    dead = {"address": "0x000000000000000000000000000000000000dead", "share": 0.11, "exchange": None,
            "is_contract": False, "treasury": False}
    pd.concat([pd.DataFrame([dead]), h]).to_csv(d / "holders_top.csv", index=False)
    return d


def test_real_shaped_data(tmp_path):
    td = load_token(_real_shaped_token(tmp_path))
    assert td.table("contract_events").empty
    assert td.table("price_weekly")["week"].iloc[0] == "2025-07-28"
    r = evaluate(td, TODAY)
    assert status(r, "1") == PASS  # no events = nothing to exclude
    assert abs(r.facts["unscheduled_26w"] - 0.10) < 1e-9  # sparse supply filled in week by week
    assert status(r, "4") == FAIL
    assert r.facts["top10_share"] < 0.16  # burned tokens don't count as a holder

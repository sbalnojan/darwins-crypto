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
    assert {c.id for c in r.checks if c.status == FAIL} == {"4", "5", "6"}


def test_slowx_passes_exclusions_but_not_quality():
    r = evaluate(load_token(SAMPLES / "SLOWX"), TODAY)
    assert r.verdict == NOT_ELIGIBLE
    assert status(r, "q4") == FAIL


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

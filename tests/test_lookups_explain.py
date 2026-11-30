"""Web lookups (overrides win, unknown stays unknown) and the per-exclusion sentences."""

import json
import shutil
from datetime import date
from types import SimpleNamespace as NS

from crypto_filter import explain, lookups
from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token
from crypto_filter.rules import EXCLUDED, FAIL, MISSING, evaluate

TODAY = date(2026, 11, 29)


def status(r, cid):
    return next(c.status for c in r.checks if c.id == cid)


def test_override_beats_lookup():
    v = lookups.values({"facts": {"control": {"value": "timelock"}, "can_freeze": {"value": None}}}, {"control": "unprotected"})
    assert v == {"control": "unprotected"}  # override wins, unknown lookup left out


def test_unknown_unlocks_means_skip():
    td = load_token(SAMPLES / "AMMX")
    td.lookups["facts"]["unlocks_next_13w"]["value"] = None
    assert status(evaluate(td, TODAY), "3") == MISSING


def test_net_dilution_uses_dune_supply_minus_holder_yield():
    td = load_token(SAMPLES / "AMMX")
    r = evaluate(td, TODAY)
    assert abs(r.facts["net_dilution"] - (r.facts["inflation_52w"] - 0.012)) < 1e-9


def test_frozen_token_is_excluded():
    td = load_token(SAMPLES / "AMMX")
    td.lookups["facts"]["can_freeze"]["value"] = True
    r = evaluate(td, TODAY)
    assert status(r, "1") == FAIL and r.verdict == EXCLUDED


def test_sentences_hide_when_data_changes():
    td = load_token(SAMPLES / "AMMX")
    r = evaluate(td, TODAY)
    c3 = next(c for c in r.checks if c.id == "3")
    assert explain.sentence(td.explanations, c3)
    td.lookups["facts"]["unlocks_next_13w"]["value"] = 0.5
    c3_new = next(c for c in evaluate(td, TODAY).checks if c.id == "3")
    assert explain.sentence(td.explanations, c3_new) is None


class FakeClient:
    def __init__(self):
        self.calls = []
        self.responses = NS(create=self.create)

    def create(self, model, input, text, tools=None):
        self.calls.append(text["format"]["name"])
        props = text["format"]["schema"]["properties"]
        if "value" in props:
            return NS(output_text=json.dumps({"value": None, "sources": [], "note": "not found"}))
        return NS(output_text=json.dumps({k: f"sentence {k}" for k in props}))


def test_lookup_and_explain_runs(tmp_path):
    d = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", d)
    client = FakeClient()
    out = lookups.run(d, {"symbol": "X"}, client=client, model="m")
    assert len([c for c in client.calls if c.startswith("fact_")]) == len(lookups.FACTS)
    assert all(f["value"] is None for f in out["facts"].values())
    td = load_token(d)
    e = explain.run(d, "X", evaluate(td, TODAY), client=client, model="m")
    assert e["checks"]["9"]["sentence"] == "sentence 9"

"""The judges with a stand-in for OpenAI: one call per criterion, results cached, scores assembled."""

import json
import shutil
import threading
from types import SimpleNamespace as NS

from crypto_filter import judges
from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token


class FakeJudgeClient:
    def __init__(self, score=4, verdict="pass", fail_web=False):
        self.prompts, self.lock = [], threading.Lock()
        self.score, self.verdict, self.fail_web = score, verdict, fail_web
        self.responses = NS(create=self.create)

    def create(self, model, input, text, tools=None):
        if tools and self.fail_web:
            raise RuntimeError("web search not available")
        with self.lock:
            self.prompts.append(input)
        props = text["format"]["schema"]["properties"]
        out = {"reason": "ok", "evidence": ["x"], "confidence": "high"}
        out.update({"verdict": self.verdict} if "verdict" in props else {"score": self.score})
        return NS(output_text=json.dumps(out))


def test_one_call_per_criterion_and_cached(tmp_path):
    d = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", d)
    (d / "judgments.json").unlink()
    client = FakeJudgeClient()
    out = judges.run(d, {"symbol": "X", "chain": "ethereum", "address": "0x1"}, {"price": 1.0}, client=client, model="m")
    assert len(client.prompts) == len(judges.FOUNDATION) + len(judges.QUALITY) == 9
    assert load_token(d).judgments == out
    assert judges.quality_score(out) == {"status": "PASS", "score": 80, "why": "Score 80, no weak link."}


def test_falls_back_without_web_search(tmp_path):
    d = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", d)
    out = judges.run(d, {}, {}, client=FakeJudgeClient(fail_web=True), model="m", web_search=True)
    assert all(j["verdict"] == "pass" for j in out["foundation"])


def test_quality_score_rules():
    def q(*scores):
        return {"quality": [{"name": f"c{i}", "score": s} for i, s in enumerate(scores)]}
    assert judges.quality_score(q(5, 5, 5, 5, 5, 1))["status"] == "FAIL"  # weak link
    assert judges.quality_score(q(3, 3, 3, 3, 3, 2))["status"] == "FAIL"  # 57 < 60
    assert judges.quality_score(q(3, 3, 3, 3, 3, None))["status"] == "PASS"  # one unknown is fine
    assert judges.quality_score(q(3, 3, 3, 3, None, None))["status"] == "MISSING"
    assert judges.quality_score(None)["status"] == "MISSING"

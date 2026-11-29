"""The agent loop with a stand-in for the OpenAI client: no key, no network."""

import json
import shutil
from types import SimpleNamespace as NS

from crypto_filter.agent import Agent, system_prompt
from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token
from crypto_filter.rules import evaluate


class FakeClient:
    """First call asks for a tool, second call answers."""

    def __init__(self, tool, args):
        self.calls = []
        self.tool, self.args = tool, args
        self.chat = NS(completions=NS(create=self.create))

    def create(self, model, messages, tools):
        self.calls.append(messages)
        if len(self.calls) == 1:
            call = NS(id="c1", function=NS(name=self.tool, arguments=json.dumps(self.args)))
            return NS(choices=[NS(message=NS(content="", tool_calls=[call]))])
        tool_msg = messages[-1]
        return NS(choices=[NS(message=NS(content=f"Done. Tool said: {tool_msg['content'][:40]}", tool_calls=None))])


def test_system_prompt_has_philosophy_rules_and_verdict():
    td = load_token(SAMPLES / "NEWT")
    p = system_prompt(td, evaluate(td))
    assert "What I Learned About Investing from Darwin" in p
    assert "Dilution overhang" in p
    assert '"verdict": "EXCLUDED"' in p
    assert "Never change it" in p


def test_tool_loop_reads_a_cached_table():
    client = FakeClient("get_table", {"name": "holders_top", "last_rows": 3})
    out = Agent(SAMPLES / "AMMX", client=client)([NS(role="user", content="Who holds it?")])
    assert out.startswith("Done. Tool said: address,share")
    assert "Tools used (1)" in out
    assert client.calls[1][-1]["role"] == "tool"


def test_no_dune_queries_for_samples():
    client = FakeClient("run_dune_query", {"sql": "select 1", "purpose": "test"})
    out = Agent(SAMPLES / "AMMX", client=client)([NS(role="user", content="Run something")])
    assert "fictional sample" in out


def test_offline_mode_is_reported(tmp_path, monkeypatch):
    monkeypatch.delenv("DUNE_API_KEY", raising=False)
    real = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", real)
    meta = json.loads((real / "meta.json").read_text())
    meta["sample"] = False
    (real / "meta.json").write_text(json.dumps(meta))
    client = FakeClient("run_dune_query", {"sql": "select 1", "purpose": "test"})
    out = Agent(real, client=client)([NS(role="user", content="Run something")])
    assert "offline mode" in out


def test_missing_openai_key_is_a_readable_message(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    out = Agent(SAMPLES / "AMMX")([NS(role="user", content="hi")])
    assert "OPENAI_API_KEY is not set" in out

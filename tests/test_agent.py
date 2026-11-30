"""The agent loop with a stand-in for the OpenAI client: no key, no network."""

import json
import shutil
from types import SimpleNamespace as NS

from crypto_filter.agent import Agent, system_prompt
from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token
from crypto_filter.rules import evaluate


def final(gen):
    """What the chat shows: marimo appends the chunks."""
    return "".join(gen)



class FakeClient:
    """Stands in for OpenAI's Responses API: first call asks for a tool, second call answers."""

    def __init__(self, tool, args):
        self.calls = []
        self.tool, self.args = tool, args
        self.responses = NS(create=self.create)

    def create(self, model, instructions, input, tools, previous_response_id=None):
        self.calls.append({"input": input, "previous": previous_response_id})
        if len(self.calls) == 1:
            call = NS(type="function_call", call_id="c1", name=self.tool, arguments=json.dumps(self.args))
            return NS(id="r1", output=[call], output_text="")
        out = input[-1]["output"]
        return NS(id="r2", output=[NS(type="message")], output_text=f"Done. Tool said: {out[:40]}")


def test_system_prompt_has_philosophy_rules_and_verdict():
    td = load_token(SAMPLES / "NEWT")
    p = system_prompt(td, evaluate(td))
    assert "What I Learned About Investing from Darwin" in p
    assert "Dilution overhang" in p
    assert '"verdict": "EXCLUDED"' in p
    assert "Never change it" in p


def test_tool_loop_reads_a_cached_table():
    client = FakeClient("get_table", {"name": "holders_top", "last_rows": 3})
    out = final(Agent(SAMPLES / "AMMX", client=client)([NS(role="user", content="Who holds it?")]))
    assert out.startswith("_Reading the cached holders_top table_")
    assert "\n\nDone. Tool said: address,share" in out
    assert "Tools used (1)" in out
    assert client.calls[1]["previous"] == "r1"
    assert client.calls[1]["input"][0]["type"] == "function_call_output"


def test_no_dune_queries_for_samples():
    client = FakeClient("run_dune_query", {"sql": "select 1", "purpose": "test"})
    out = final(Agent(SAMPLES / "AMMX", client=client)([NS(role="user", content="Run something")]))
    assert "fictional sample" in out


def test_offline_mode_is_reported(tmp_path, monkeypatch):
    monkeypatch.delenv("DUNE_API_KEY", raising=False)
    real = tmp_path / "tok"
    shutil.copytree(SAMPLES / "AMMX", real)
    meta = json.loads((real / "meta.json").read_text())
    meta["sample"] = False
    (real / "meta.json").write_text(json.dumps(meta))
    client = FakeClient("run_dune_query", {"sql": "select 1", "purpose": "test"})
    out = final(Agent(real, client=client)([NS(role="user", content="Run something")]))
    assert "offline mode" in out


def test_missing_openai_key_is_a_readable_message(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    out = final(Agent(SAMPLES / "AMMX")([NS(role="user", content="hi")]))
    assert "OPENAI_API_KEY is not set" in out


def test_history_from_before_a_token_switch_is_dropped():
    client = FakeClient("get_table", {"name": "price_weekly", "last_rows": 1})
    old = [NS(role="user", content="about AMMX"), NS(role="assistant", content="AMMX answer")]
    final(Agent(SAMPLES / "NEWT", client=client)(old + [NS(role="user", content="about NEWT")]))
    assert client.calls[0]["input"] == [{"role": "user", "content": "about NEWT"}]


def test_chat_chunks_are_append_only():
    client = FakeClient("get_table", {"name": "holders_top"})
    chunks = list(Agent(SAMPLES / "AMMX", client=client)([NS(role="user", content="Who holds it?")]))
    assert chunks[0].startswith("_Reading the cached holders_top table")
    assert "Thinking" not in "".join(chunks)

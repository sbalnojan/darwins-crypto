"""Saving an analysis: the record itself, and the branch + PR made from a separate worktree."""

import json
import shutil
import subprocess
from datetime import date, datetime, timezone
from types import SimpleNamespace as NS

from crypto_filter import record
from crypto_filter.config import SAMPLES
from crypto_filter.data import load_token
from crypto_filter.rules import evaluate

TODAY = date(2026, 11, 29)
NOW = datetime(2026, 11, 30, 9, 15, tzinfo=timezone.utc)


def _newt():
    td = load_token(SAMPLES / "NEWT")
    return td, evaluate(td, TODAY)


def test_markdown_has_notes_verdict_sentences_and_chat():
    td, r = _newt()
    chat = [NS(role="user", content="Why out?"), NS(role="assistant", content="Unlocks and mints.")]
    md = record.markdown(td, r, "Not touching this.", chat, saved_at=NOW)
    assert md.startswith("# NEWT · excluded until 2027-02-28")
    assert "## My notes\n\nNot touching this." in md
    assert "| 3 | Dilution overhang |" in md and "**FAIL**" in md
    assert "**Me**\n\nWhy out?" in md and "**Agent**\n\nUnlocks and mints." in md


def test_write_makes_a_complete_folder(tmp_path):
    td, r = _newt()
    out = record.write(tmp_path / "a", td, r, "n", with_charts=False, saved_at=NOW)
    snap = json.loads((out / "snapshot.json").read_text())
    assert snap["result"]["verdict"] == "EXCLUDED" and snap["judgments"]["foundation"]
    assert (out / "tables" / "price_weekly.csv").exists()
    assert "## Exclusions" in (out / "README.md").read_text()


def test_charts_render_when_vl_convert_is_there(tmp_path):
    td, _ = _newt()
    files = record._charts(tmp_path, td)
    assert not files or all((tmp_path / f).read_bytes()[:4] == b"\x89PNG" for f in files)


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_open_pr_pushes_a_branch_without_touching_the_checkout(tmp_path):
    remote = tmp_path / "remote.git"
    _git("init", "-q", "--bare", "-b", "main", str(remote), cwd=tmp_path)
    work = tmp_path / "work"
    _git("clone", "-q", str(remote), str(work), cwd=tmp_path)
    for k, v in [("user.name", "t"), ("user.email", "t@t")]:
        _git("config", k, v, cwd=work)
    (work / "README.md").write_text("x\n")
    _git("add", ".", cwd=work)
    _git("commit", "-q", "-m", "init", cwd=work)
    _git("push", "-q", "origin", "main", cwd=work)

    td, r = _newt()
    seen = {}

    def fake_pr(root, branch, title, body):
        seen.update(branch=branch, title=title, body=body)
        return "https://example/pr/1"

    out = record.open_pr(td, r, "my notes", root=work, with_charts=False, create_pr=fake_pr, now=NOW)
    assert out == {"branch": "analysis/2026-11-29-newt-base-0915", "path": "analyses/2026-11-29-newt-base-0915",
                   "url": "https://example/pr/1"}
    assert seen["title"] == "Analysis: NEWT · excluded until 2027-02-28" and "my notes" in seen["body"]
    files = subprocess.run(["git", "ls-tree", "-r", "--name-only", out["branch"]], cwd=remote, capture_output=True, text=True).stdout
    assert "analyses/2026-11-29-newt-base-0915/README.md" in files
    # the notebook's checkout is untouched: same branch, nothing new on disk, no leftover worktree
    assert subprocess.run(["git", "branch", "--show-current"], cwd=work, capture_output=True, text=True).stdout.strip() == "main"
    assert not (work / "analyses").exists()
    assert len(subprocess.run(["git", "worktree", "list"], cwd=work, capture_output=True, text=True).stdout.splitlines()) == 1

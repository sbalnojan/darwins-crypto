import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="Crypto investing like Darwin, part 1", css_file="darwin.css")


@app.cell
def _():
    import os
    import sys
    from pathlib import Path

    import marimo as mo

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from crypto_filter import charts, dune, explain, judges, lookups, record, registers, view
    from crypto_filter.agent import Agent
    from crypto_filter.data import list_tokens, load_token
    from crypto_filter.rules import EXCLUDED, evaluate
    return (Agent, EXCLUDED, charts, dune, evaluate, explain, judges, list_tokens, load_token, lookups, mo, os, record, registers, view)


@app.cell
def _(mo, view):
    mo.Html(view.hero())
    return


@app.cell
def _(mo):
    get_refresh, set_refresh = mo.state(0)
    get_pick, set_pick = mo.state(None)
    return get_pick, get_refresh, set_pick, set_refresh


@app.cell
def _(dune, get_pick, get_refresh, list_tokens, mo):
    get_refresh()
    tokens = list_tokens()
    _default = get_pick() if get_pick() in tokens else next(iter(tokens), None)
    picker = mo.ui.dropdown(options=list(tokens), value=_default, label="Token")
    chain_in = mo.ui.dropdown(options=dune.SUPPORTED_CHAINS, value="ethereum", label="Chain")
    address_in = mo.ui.text(placeholder="0x… contract address", label="Address", full_width=True)
    symbol_in = mo.ui.text(placeholder="e.g. UNI", label="Symbol")
    fetch_btn = mo.ui.run_button(label="Fetch from Dune", disabled=not dune.has_key())
    _key = ("Runs 6 Dune queries; about 50 credits for a large token." if dune.has_key()
            else "No `DUNE_API_KEY` yet, so only cached tokens and the three fictional samples are available.")
    mo.vstack([
        picker,
        mo.accordion({"Fetch a new token from Dune": mo.vstack([
            mo.hstack([chain_in, symbol_in], justify="start"), address_in, fetch_btn, mo.md(f"_{_key}_")])}),
    ])
    return address_in, chain_in, fetch_btn, picker, symbol_in, tokens


@app.cell
def _(address_in, chain_in, dune, fetch_btn, list_tokens, mo, set_pick, set_refresh, symbol_in):
    mo.stop(not fetch_btn.value)
    _addr = address_in.value.strip()
    mo.stop(not _addr.startswith("0x") or len(_addr) != 42, mo.callout(mo.md("Enter a 42-character `0x…` address."), kind="warn"))
    with mo.status.spinner(title="Running 6 Dune queries…"):
        _spent = dune.fetch_token(chain_in.value, _addr, symbol_in.value.strip() or None)
    _label = next((k for k, v in list_tokens().items() if v.name == f"{chain_in.value}_{_addr.lower()}"), None)
    set_pick(_label)
    set_refresh(lambda n: n + 1)
    mo.md(f"Fetched · {sum(c or 0 for c in _spent.values()):.1f} credits")
    return


@app.cell
def _(EXCLUDED, evaluate, load_token, mo, os, picker, registers, tokens, view):
    mo.stop(picker.value is None, mo.md("_No tokens yet._"))
    folder = tokens[picker.value]
    td = load_token(folder)
    result = evaluate(td)
    if result.verdict == EXCLUDED and not td.is_sample:
        registers.record_exclusion(td.symbol, td.meta.get("chain", ""), td.meta.get("address", ""), result.as_of, result.until, result.reasons)
    llm_btn = mo.ui.run_button(label="Run the LLM pass" if not td.judgments else "Run the LLM pass again",
                               disabled=td.is_sample or not os.environ.get("OPENAI_API_KEY"))
    _note = ("Fictional sample: its lookups, answers and sentences are made up and fixed." if td.is_sample else
             "Looks up the facts that aren't on-chain, answers the foundation and quality questions, and writes the "
             "sentences: 20 OpenAI calls with web search. Results are saved with the token.")
    mo.vstack([mo.Html(view.token_card(td, result)), llm_btn, mo.md(f"_{_note}_")], gap=0.5)
    return folder, llm_btn, result, td


@app.cell
def _(evaluate, explain, folder, judges, llm_btn, load_token, lookups, mo, picker, result, set_pick, set_refresh, td):
    mo.stop(not llm_btn.value)
    with mo.status.spinner(title="Looking up facts and asking the questions…"):
        lookups.run(folder, td.meta)
        judges.run(folder, td.meta, result.facts)
    with mo.status.spinner(title="Writing the sentences…"):
        explain.run(folder, td.symbol, evaluate(load_token(folder)))
    set_pick(picker.value)  # stay on this token after the refresh
    set_refresh(lambda n: n + 1)
    return


@app.cell
def _(charts, mo, td, view):
    mo.vstack([
        mo.Html(view.section(2, "On-chain picture",
                             "Weekly price with its 40-week average, supply after mints and burns, the biggest holders, "
                             "and DEX volume. All from Dune.")),
        mo.hstack([charts.price(td), charts.supply(td)], widths="equal", gap=1.5),
        mo.hstack([charts.holders(td), charts.dex(td)], widths="equal", gap=1.5),
    ])
    return


@app.cell
def _(mo, result, td, view):
    mo.vstack([
        mo.Html(view.section(3, f"Exclusions · {view.counts(result.checks)}",
                             "Nine rules that rule a token out. One fail excludes it for 13 weeks; missing data means skip. "
                             "The sentence in each row is written by an LLM from the numbers below it. The numbers come from "
                             "Dune or, where it says so, from a web lookup.")),
        mo.Html(view.checks_table(td, result.checks)),
        mo.Html(view.foundation_panel(td)),
    ])
    return


@app.cell
def _(mo, result, td, view):
    mo.vstack([
        mo.Html(view.section(4, "Quality",
                             "Six questions based on what Pulak Prasad calls a high-quality business, adapted to tokens. "
                             "Each is a separate LLM call with web search, scored 0 to 5. The scores add up to a score out of 100.")),
        mo.Html(view.quality_panel(td, result)),
    ])
    return


@app.cell
def _(Agent, folder, mo, view):
    chat = mo.ui.chat(
        Agent(folder),
        prompts=["Why did it get this verdict?", "What would have to change?", "Who are the top holders?",
                 "How does it compare with the other tokens I've looked at?"],
        max_height=680,
    )
    mo.vstack([
        mo.Html(view.section(5, "Let's talk about it",
                             "A chat with an LLM that has the philosophy, the rules, this token's numbers and the answers above. "
                             "It can read the cached tables and run new Dune queries (they cost credits). It can't change the "
                             "verdict. After switching tokens it starts a new conversation; ⟳ clears the old messages.",
                             anchor="talk")),
        chat,
    ])
    return


@app.cell
def _(mo, td, view):
    notes = mo.ui.text_area(placeholder="What do I make of it? What would change my mind?", full_width=True, rows=5)
    with_chat = mo.ui.checkbox(value=True, label="Include the chat")
    save_btn = mo.ui.run_button(label="Save as a pull request", disabled=td.is_sample)
    _note = ("Fictional sample: nothing to save." if td.is_sample else
             "Writes my notes, the verdict, every check with its sources, the answers, the charts, the Dune tables and the chat "
             "to analyses/ on a new branch, and opens a pull request. The checkout this notebook runs in isn't touched.")
    mo.vstack([
        mo.Html(view.section(6, "Save to the log", "A due-diligence record, kept in this repo.", anchor="save")),
        notes, with_chat, save_btn, mo.md(f"_{_note}_"),
    ], gap=0.6)
    return notes, save_btn, with_chat


@app.cell
def _(chat, mo, notes, record, result, save_btn, td, with_chat):
    mo.stop(not save_btn.value)
    try:
        with mo.status.spinner(title="Writing the record and opening the pull request…"):
            _out = record.open_pr(td, result, notes.value, chat.value if with_chat.value else None)
        _msg = mo.callout(mo.md(f"Saved to `{_out['path']}` · **[open the pull request]({_out['url']})**"), kind="success")
    except Exception as _e:
        _msg = mo.callout(mo.md(f"**Couldn't save:** {_e}"), kind="danger")
    _msg
    return


if __name__ == "__main__":
    app.run()

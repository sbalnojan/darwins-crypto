import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="Crypto investing like Darwin · part 1", css_file="darwin.css")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from crypto_filter import charts, dune, judges, registers, view
    from crypto_filter.agent import Agent
    from crypto_filter.data import list_tokens, load_token
    from crypto_filter.rules import EXCLUDED, evaluate
    import os
    return (Agent, EXCLUDED, charts, dune, evaluate, judges, list_tokens, load_token, mo, os, registers, view)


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
def _(dune, get_pick, get_refresh, list_tokens, mo, view):
    get_refresh()
    tokens = list_tokens()
    _default = get_pick() if get_pick() in tokens else next(iter(tokens), None)
    picker = mo.ui.dropdown(options=list(tokens), value=_default, label="Token")
    chain_in = mo.ui.dropdown(options=dune.SUPPORTED_CHAINS, value="ethereum", label="Chain")
    address_in = mo.ui.text(placeholder="0x… contract address", label="Address", full_width=True)
    symbol_in = mo.ui.text(placeholder="e.g. UNI", label="Symbol")
    fetch_btn = mo.ui.run_button(label="Fetch from Dune", disabled=not dune.has_key())
    _key = ("Dune key found. Fetching runs 6 queries and costs credits (about 50 for a large token)." if dune.has_key()
            else "No `DUNE_API_KEY` yet, so only cached tokens and the three fictional samples are available.")
    mo.vstack([
        mo.Html(view.section(1, "Token")),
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
def _(evaluate, load_token, mo, picker, tokens, view):
    mo.stop(picker.value is None, mo.md("_No tokens yet._"))
    folder = tokens[picker.value]
    td = load_token(folder)
    result = evaluate(td)
    mo.Html(view.token_card(td, result))
    return folder, result, td


@app.cell
def _(mo, result, view):
    mo.vstack([
        mo.Html(view.section(2, "Exclusions", view.counts(result.checks) + " · one fail excludes for 13 weeks")),
        mo.Html(view.checks_table(result.checks)),
    ])
    return


@app.cell
def _(EXCLUDED, mo, os, registers, result, td, view):
    if result.verdict == EXCLUDED and not td.is_sample:
        registers.record_exclusion(td.symbol, td.meta.get("chain", ""), td.meta.get("address", ""), result.as_of, result.until, result.reasons)
    judge_btn = mo.ui.run_button(label="Run LLM judges (9 calls)" if not td.judgments else "Run LLM judges again",
                                 disabled=td.is_sample or not os.environ.get("OPENAI_API_KEY"))
    _note = ("Sample token: its judgments are fictional and fixed." if td.is_sample else
             "Each criterion is its own LLM call with its own rubric (with web search). Results are cached with the token.")
    mo.vstack([
        mo.Html(view.section(3, "Quality, the Prasad way",
                             "Six judges score what numbers can't: advantage, economics, leverage, stewards, pace of change, "
                             "dependencies. Three more judge the long-term foundation (exclusion 9).")),
        mo.Html(view.judges_panel(td, result)),
        mo.hstack([judge_btn, mo.md(f"_{_note}_")], justify="start", align="center"),
        mo.Html(view.section(4, "Verdict")),
        mo.Html(view.verdict(result)),
    ])
    return (judge_btn,)


@app.cell
def _(folder, judges, judge_btn, mo, picker, result, set_pick, set_refresh, td):
    mo.stop(not judge_btn.value)
    with mo.status.spinner(title="Nine judges at work…"):
        judges.run(folder, td.meta, result.facts)
    set_pick(picker.value)  # stay on this token after the refresh
    set_refresh(lambda n: n + 1)
    return


@app.cell
def _(charts, mo, td, view):
    mo.vstack([
        mo.Html(view.section(5, "On-chain picture")),
        mo.hstack([charts.price(td), charts.supply(td)], widths="equal", gap=1.5),
        mo.hstack([charts.holders(td), charts.dex(td)], widths="equal", gap=1.5),
    ])
    return


@app.cell
def _(Agent, folder, mo, view):
    agent = Agent(folder)
    chat = mo.ui.chat(
        agent,
        prompts=["Why did it get this verdict?", "What would have to change?", "Who are the top holders?",
                 "How does it compare with the other tokens I've looked at?"],
        max_height=680,
    )
    mo.vstack([
        mo.Html(view.section(6, "Ask the agent",
                             "Knows the philosophy, the rules, this verdict and every number behind it. Reads the cached tables "
                             "and, with a Dune key, runs new queries. Never changes the verdict. After switching tokens it starts "
                             "fresh; clear old messages with the ⟳ button.")),
        chat,
    ])
    return


if __name__ == "__main__":
    app.run()

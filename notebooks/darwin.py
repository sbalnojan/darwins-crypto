import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="Darwin's crypto filter")


@app.cell
def _():
    import sys
    from datetime import date, timedelta
    from pathlib import Path

    import marimo as mo

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from crypto_filter import charts, dune, registers, view
    from crypto_filter.agent import Agent
    from crypto_filter.data import list_tokens, load_token
    from crypto_filter.rules import EXCLUDED, ELIGIBLE, evaluate
    return (Agent, EXCLUDED, ELIGIBLE, charts, date, dune, evaluate, list_tokens, load_token, mo, registers, timedelta, view)


@app.cell
def _(mo):
    mo.md("""
    # One token in. One verdict out.

    Eliminate first, then look for demonstrated strength at a fair price. Every number comes from Dune
    (or from the fictional samples, if you have no Dune key yet). Rules: `docs/rules.md`.
    *A screening tool for my own judgment, not investment advice.*
    """)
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
    _key = ("Dune key found: fetching runs 6 queries and costs credits." if dune.has_key()
            else "No `DUNE_API_KEY` yet, so only the cached tokens and the three fictional samples are available.")
    mo.vstack([
        mo.md("### 1 · Pick a token"),
        picker,
        mo.accordion({"…or fetch a new token from Dune": mo.vstack([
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
    mo.md(f"Fetched. Credits: {_spent}")
    return


@app.cell
def _(evaluate, load_token, mo, picker, tokens):
    mo.stop(picker.value is None, mo.md("_No tokens yet._"))
    folder = tokens[picker.value]
    td = load_token(folder)
    result = evaluate(td)
    _banner = mo.callout(mo.md(f"**{td.symbol} is a fictional sample.** {td.meta.get('name', '')}. The numbers are invented to show the flow."),
                         kind="neutral") if td.is_sample else mo.md(f"`{td.meta.get('chain')}` · `{td.meta.get('address')}` · fetched {td.meta.get('fetched_at', '?')}")
    _banner
    return folder, result, td


@app.cell
def _(mo, result, view):
    mo.vstack([
        mo.md(f"### 2 · Level 1 · Exclusions  \n<span style='color:#5F5D56'>{view.counts(result.checks)}</span>"),
        mo.Html(view.checks_table(result.checks)),
    ])
    return


@app.cell
def _(EXCLUDED, mo, registers, result, td, view):
    if result.verdict == EXCLUDED:
        _q = mo.md("### 3 · Levels 2–3 · not scored\n\nExcluded at Level 1, so quality isn't scored. The trend numbers are shown for reference only.")
    else:
        _q = mo.md("### 3 · Levels 2–3 · Quality and fair price\n\nLevel 3's fair-price guardrail is exclusion #5 above.")
    _kind, _text = view.verdict(result)
    if result.verdict == EXCLUDED and not td.is_sample:
        registers.record_exclusion(td.symbol, td.meta.get("chain", ""), td.meta.get("address", ""), result.as_of, result.until, result.reasons)
    mo.vstack([_q, mo.Html(view.checks_table(result.quality, with_threshold=False)),
               mo.md("### 4 · Verdict"), mo.callout(mo.md(_text), kind=_kind)])
    return


@app.cell
def _(charts, mo, td):
    mo.vstack([
        mo.md("### 5 · Charts"),
        mo.hstack([charts.price(td), charts.supply(td)], widths="equal"),
        mo.hstack([charts.holders(td), charts.dex(td)], widths="equal"),
    ])
    return


@app.cell
def _(ELIGIBLE, date, mo, result, td, timedelta):
    prob = mo.ui.slider(start=0.05, stop=0.95, step=0.05, value=0.55, label="Probability the price is higher in USD on the check date", show_value=True, full_width=True)
    check_on = mo.ui.date(value=(date.today() + timedelta(weeks=13)).isoformat(), label="Check date")
    save_btn = mo.ui.run_button(label="Save my call", disabled=td.is_sample or result.verdict != ELIGIBLE)
    if result.verdict != ELIGIBLE:
        _note = "No call: only eligible tokens get one. You'd be betting on a token your rules turned down."
    elif td.is_sample:
        _note = "Sample token: calls aren't saved."
    else:
        _note = "Saved to `data/calls.csv` and checked against Dune prices on the date."
    mo.vstack([mo.md("### 6 · My call"), prob, mo.hstack([check_on, save_btn], justify="start"), mo.md(f"_{_note}_")])
    return check_on, prob, save_btn


@app.cell
def _(check_on, mo, prob, registers, result, save_btn, td):
    if save_btn.value:
        registers.save_call(td.symbol, td.meta.get("chain", ""), td.meta.get("address", ""), prob.value,
                            check_on.value.isoformat(), result.facts.get("price"))
    _calls = registers.calls()
    _b = registers.brier(_calls)
    mo.vstack([
        mo.md(f"**My calls so far:** {len(_calls)}" + (f" · Brier score {_b:.3f} (lower is better)" if _b is not None else " · none checked yet")),
        mo.ui.table(_calls, selection=None) if len(_calls) else mo.md(""),
    ])
    return


@app.cell
def _(Agent, folder, mo):
    agent = Agent(folder)
    chat = mo.ui.chat(
        agent,
        prompts=["Why did it get this verdict?", "What would have to change?", "Who are the top holders?",
                 "How does it compare with the other tokens I've looked at?"],
        max_height=640,
    )
    mo.vstack([
        mo.md("### 7 · Agent\n\nKnows the philosophy, the rules, this verdict and every number behind it. "
              "Reads the cached tables and, with a Dune key, runs new queries. It never changes the verdict. "
              "After switching tokens it starts fresh; clear old messages with the ⟳ button."),
        chat,
    ])
    return


if __name__ == "__main__":
    app.run()

"""A small local catalog of Dune tables the agent can search before writing SQL.

Columns are taken from Dune's data catalog docs. It's deliberately short: the tables
this project uses, plus a few that answer common follow-ups.
"""

TABLES = [
    {"table": "prices.day", "about": "Daily USD price per token. Filter on blockchain + contract_address + timestamp range.",
     "columns": "blockchain, contract_address (varbinary), symbol, price, decimals, timestamp"},
    {"table": "prices.hour", "about": "Hourly USD price per token.",
     "columns": "blockchain, contract_address, symbol, price, decimals, timestamp"},
    {"table": "prices.latest", "about": "Latest known USD price per token.",
     "columns": "blockchain, contract_address, symbol, price, decimals, timestamp"},
    {"table": "dex.trades", "about": "Every EVM DEX swap. Partitioned by blockchain, project, block_month: always filter on blockchain and a time range.",
     "columns": "blockchain, project, version, block_month, block_date, block_time, token_bought_symbol, token_sold_symbol, "
                "token_pair, token_bought_amount, token_sold_amount, amount_usd, token_bought_address, token_sold_address, "
                "taker, maker, project_contract_address, tx_hash, tx_from, tx_to"},
    {"table": "dex_solana.trades", "about": "Solana DEX swaps (not used in v1).",
     "columns": "block_time, project, token_bought_mint_address, token_sold_mint_address, amount_usd, trader_id"},
    {"table": "tokens.transfers", "about": "ERC20 and native transfers on all EVM chains. Partitioned by blockchain, block_date. "
                                         "Mints come from 0x000…000, burns go to it.",
     "columns": "blockchain, block_date, block_time, contract_address, symbol, \"from\", \"to\", amount, amount_raw, amount_usd, tx_hash"},
    {"table": "<chain>.logs", "about": "Raw event logs per EVM chain, e.g. ethereum.logs. Match events with topic0 = keccak(to_utf8('Event(type,...)')).",
     "columns": "block_time, block_date, contract_address, topic0, topic1, topic2, topic3, data, tx_hash"},
    {"table": "<chain>.creation_traces", "about": "Contract deployments per chain; join on address to tell contracts from wallets.",
     "columns": "block_time, address, \"from\", code, tx_hash"},
    {"table": "cex.addresses", "about": "Known centralized-exchange wallets (verify name on first use).",
     "columns": "blockchain, address, cex_name, distinct_name"},
    {"table": "labels.addresses", "about": "Address labels from the community (verify name on first use).",
     "columns": "blockchain, address, name, category, label_type, model_name"},
    {"table": "tokens.erc20", "about": "Token metadata: symbol and decimals per contract.",
     "columns": "blockchain, contract_address, symbol, decimals"},
]


def search(term: str) -> list[dict]:
    t = term.lower()
    words = [w for w in t.replace(",", " ").split() if w]
    scored = []
    for row in TABLES:
        text = " ".join(row.values()).lower()
        score = sum(text.count(w) for w in words)
        if score:
            scored.append((score, row))
    return [r for _, r in sorted(scored, key=lambda x: -x[0])] or TABLES

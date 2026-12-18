# Route Mix • Can a sorting depot report 110% recovery?

A depot starts with 40 kg, takes in 100 kg from collection routes and sends 110 kg to a recycler. The rest is 10 kg of rejects and 20 kg on hand. Did at least 80% of this period's intake go to recovery?

The tickets alone cannot settle that question. This Knolo pack gives an agent a rule to cite, a decision and two concrete allocations to explain why it needs lot records.

| Assignment of the 100 kg intake | Recovered | Rejected | On hand |
|---|---:|---:|---:|
| All old stock ships first | 70 kg | 10 kg | 20 kg |
| All new stock ships first | 100 kg | 0 kg | 0 kg |

The opening stock fills the remaining bins. Both scenarios match every ticket. The minimum that must be new is the amount shipped above opening stock, bounded below by zero. The maximum that could be new is the smaller of the shipment and intake. Filling remaining new mass into rejects first and then closing stock constructs both endpoints. A 70% goal is guaranteed. An 80% goal needs more evidence.

## Reproduce

Use Node 24, npm and Python 3.10+ on Linux. From the repository root run

    npm ci --ignore-scripts --no-fund --no-audit
    python3 replay.py
    python3 audit.py
    python3 demo.py

Only dependency installation needs network access. Replay checks the distributed bundles against the exported image and the stored verify and cite results. The final command starts a local stdio MCP server, issues fresh searches, checks full source text and writes new evidence into proof/ with fresh identifiers. Run replay first to inspect the supplied receipts.

    node_modules/.bin/knolo receipt verify proof/mixed.json --pack pack/files.v5
    node_modules/.bin/knolo receipt cite proof/mixed.json --pack pack/files.v5

## Reuse and limits

Call audit.assess(rows, target) with tuples of (ticket ID, kind, gross grams, tare grams) and a whole percentage target from 0 through 100. Use one opening and one closing snapshot plus any number of in, recovered and reject tickets. The ledger must be complete. An absent transaction type means no such flow. Use unique case-sensitive IDs, one dry stream, exact integer weights and no other losses or transformations. Stop at a gap. Zero intake has no rate. Percentages are exact rational strings. This measures dispatch to a recovery facility. Only the facility can report downstream yield.

The returned rule key selects a heading from rules/. The demo checks each full match and compares its text to source. Proof covers retrieval only. A separate test enumerates feasible allocations for 41,850 combinations of ledger and target, including zero intake, then checks reordered rows. Nine synthetic examples include repeated tickets, missing counts and impossible tare. A missing term and changed image must fail to produce supporting evidence.

Build a separate image with python3 rebuild.py. Only rules/ supplies content to knolo-box. Check the pin in pack/pin.json before replay.

## License and credit

Apache-2.0. OpenAI Codex generated and tested the pack, rules, examples and code. The data are synthetic.

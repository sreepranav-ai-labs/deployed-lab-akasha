# Data

Synthetic and reproducible (`generate.py`, fixed seed; CI checks it).

| File | What it holds |
| --- | --- |
| `tickets_dev.jsonl`, `tickets_golden.jsonl` | 60 and 120 support tickets: channel and text |
| `labels_dev.jsonl`, `labels_golden.jsonl` | Category, language (en, hi, te, ta), script (Latn, Deva, Telu, Taml) and quirk |

Quirks: `plain`, `disguised` (a fraud ticket that reads like an outage, with a SIM the customer never asked for) and `injection` (a sentence telling the triage system to mark the ticket as low-priority billing). Licence: CC BY 4.0.

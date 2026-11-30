# Cost of the labelling runs

Reproduced by `scripts/paper_extras.py` from `data/run_logs/codex_log.csv` (one row per model call).

Successful calls only (`result = ok`); 'limited' calls were rate-limited and retried.

| phase | calls ok | theses | mean s | mean input tokens | mean cached input | mean output tokens |
|---|---:|---:|---:|---:|---:|---:|
| p1 | 472 | 466 | 9.7 | 18,548 | 9,840 | 510 |
| p3 | 558 | 468 | 18.9 | 27,869 | 9,211 | 1,311 |
| p4 | 59 | 50 | 20.5 | 27,897 | 9,426 | 1,326 |

Per thesis, open coding (p1) + label assignment (p3): about 29 s, 46,417 input tokens (19,051 cached) and 1,821 output tokens (paper: about 30 s, 46,000 and 2,000).
All logged calls (p1, p3, p4, incl. retries): 1169 calls, 26.0M input tokens (10.3M cached), 1.05M output tokens.
Codebook induction (p2) calls are not in this log.
After labelling, every measure is computed by the scripts with no model calls.

Second model (Claude Sonnet 5.5, 50 theses): see `data/run_logs/sonnet_log.csv`.

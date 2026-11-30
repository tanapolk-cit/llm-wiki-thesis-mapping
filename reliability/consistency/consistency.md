# Labelling consistency (50-thesis sample)

Generated 2026-11-30T20:59:36+07:00 by scripts/consistency.py. p3 = the released labels (gpt-5.6-sol), p4 = an independent re-run of the same model and prompt on the 50-thesis sample, second model = `claude-sonnet-5-5` with the same prompt, excerpts and locked codebook.

Pooled Cohen's kappa over (thesis x label) presence; TRIZ "none" counts as its own label. These are consistency measures, not correctness.

| comparison | n | dimension | pooled kappa | exact-set agreement | mean Jaccard |
|---|---:|---|---:|---:|---:|
| Codex p3 vs Codex p4 (same model, independent re-run) | 50 | topics | 0.837 | 72.0% | 0.807 |
| Codex p3 vs Codex p4 (same model, independent re-run) | 50 | methods | 0.958 | 82.0% | 0.937 |
| Codex p3 vs Codex p4 (same model, independent re-run) | 50 | triz | 0.760 | 40.0% | 0.687 |
| claude-sonnet-5-5 vs Codex p3 (second model) | 50 | topics | 0.782 | 58.0% | 0.757 |
| claude-sonnet-5-5 vs Codex p3 (second model) | 50 | methods | 0.890 | 52.0% | 0.824 |
| claude-sonnet-5-5 vs Codex p3 (second model) | 50 | triz | 0.576 | 18.0% | 0.482 |
| claude-sonnet-5-5 vs Codex p4 | 50 | topics | 0.846 | 64.0% | 0.807 |
| claude-sonnet-5-5 vs Codex p4 | 50 | methods | 0.896 | 56.0% | 0.839 |
| claude-sonnet-5-5 vs Codex p4 | 50 | triz | 0.582 | 24.0% | 0.512 |

TRIZ applicability (yes/no), second model vs p3: agreement 84.0%, kappa 0.170; 'yes' rate second model 82.0%, p3 98.0%.

Disagreements: 8 theses, of which 8 are 'p3 applies a principle, second model none': t1046, t1148, t1167, t1354, t1380, t1429, t1511, t1544.

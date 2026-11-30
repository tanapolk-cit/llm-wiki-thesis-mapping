# Cross-model agreement

Generated 2026-10-30T21:50:50+07:00 by cross_model_check.py. Second model: `claude-sonnet-5-5` (Claude CLI, no tools), same `p4` prompt, excerpts and locked codebook (sha256 e84246235ecf) as the Codex runs. Sample: the p4 stability sample (50 theses); valid sonnet outputs: 50.

Pooled Cohen's kappa over (thesis x label) presence; TRIZ "none" counts as its own label. This measures consistency across model families, not correctness.

| comparison | n | dimension | pooled kappa | exact-set agreement | mean Jaccard |
|---|---:|---|---:|---:|---:|
| sonnet vs Codex p3 (labels_v2) | 50 | topics | 0.782 | 58.0% | 0.757 |
| sonnet vs Codex p3 (labels_v2) | 50 | methods | 0.890 | 52.0% | 0.824 |
| sonnet vs Codex p3 (labels_v2) | 50 | triz | 0.576 | 18.0% | 0.482 |
| sonnet vs Codex p4 (re-run) | 50 | topics | 0.846 | 64.0% | 0.807 |
| sonnet vs Codex p4 (re-run) | 50 | methods | 0.896 | 56.0% | 0.839 |
| sonnet vs Codex p4 (re-run) | 50 | triz | 0.582 | 24.0% | 0.512 |
| Codex p3 vs Codex p4 (within-model reference) | 50 | topics | 0.837 | 72.0% | 0.807 |
| Codex p3 vs Codex p4 (within-model reference) | 50 | methods | 0.958 | 82.0% | 0.937 |
| Codex p3 vs Codex p4 (within-model reference) | 50 | triz | 0.760 | 40.0% | 0.687 |

TRIZ applicability (yes/no), sonnet vs p3: agreement 84.0%, kappa 0.170; 'yes' rate sonnet 82.0%, p3 98.0%.

Calls: 50 (50 valid on the attempt they were made); mean 31 s per call.

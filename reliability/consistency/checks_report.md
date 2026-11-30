# Relabelling consistency checks

Generated 2026-10-30T19:10:04+07:00 by relabel_checks.py; pilot=False; v2 theses with valid p3: 468.

## (a) Batch effect - stratified chi-square within department

v1 batches: worker batches (5); v2 batches: 5 consecutive blocks of the worklist.

| dimension | version | chi2 | df | p | min expected |
|---|---|---:|---:|---:|---:|
| topics | v1 | 1394.3 | 626 | 0.0000 | 0.01 |
| topics | v2 | 435.5 | 428 | 0.3904 | 0.12 |
| methods | v1 | 1266.4 | 672 | 0.0000 | 0.01 |
| methods | v2 | 563.2 | 580 | 0.6837 | 0.12 |
| triz | v1 | 501.7 | 214 | 0.0000 | 0.01 |
| triz | v2 | 537.3 | 596 | 0.9591 | 0.08 |

## (b) Stability - p3 vs p4 re-run

Theses with both outputs: 50.

| dimension | pooled kappa | exact-set agreement | mean Jaccard |
|---|---:|---:|---:|
| topics | 0.837 | 72.0% | 0.807 |
| methods | 0.958 | 82.0% | 0.937 |
| triz | 0.760 | 40.0% | 0.687 |

## (c) v1 vs v2

| dimension | version | distinct labels | largest label | share | labels/thesis |
|---|---|---:|---|---:|---:|
| topics | v1 | 62 | manufacturing-automation | 43.8% | 1.70 |
| topics | v2 | 35 | engineering-technical-education | 15.0% | 1.32 |
| methods | v1 | 72 | mechanical-design-and-fabrication | 38.9% | 2.47 |
| methods | v2 | 40 | sensing-and-data-acquisition | 18.6% | 2.90 |
| triz | v1 | 18 | 28 | 42.9% | 1.58 |
| triz | v2 | 35 | 1 | 29.9% | 2.16 |

TRIZ v1 vs v2 (same 40-principle vocabulary): pooled kappa 0.217, mean Jaccard 0.191.

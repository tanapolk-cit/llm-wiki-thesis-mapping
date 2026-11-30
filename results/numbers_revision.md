## N4 - metadata completeness (generated 2026-11-29T18:06:29+07:00 by ops/scripts/metadata_completeness.py; corpus_version 3; N = 468)

| field | missing | % |
|---|---:|---:|
| title_th | 0 | 0.0 |
| title_en | 54 | 11.5 |
| authors | 17 | 3.6 |
| advisors | 49 | 10.5 |
| year_be | 0 | 0.0 |
| year_ce | 4 | 0.9 |
| academic_year_be | 0 | 0.0 |
| faculty | 4 | 0.9 |
| department | 0 | 0.0 |
| program | 433 | 92.5 |
| keywords | 179 | 38.2 |
| source_pdf | 0 | 0.0 |
| source_text | 0 | 0.0 |

- academic year inferred (not printed on title page): 142 (30.3%)
- extraction_status: {'text_ok': 467, 'text_noisy': 1}
- notes missing at least one of authors/advisors/title_en/keywords: 237 (50.6%)

## R2.1a - extraction quality within the 468-thesis scope (recounted 2026-11-29)

- Triage (ops/triage_manifest.csv, ids in ops/label_graph.json): text_ok 467, text_noisy 1 (t1390); no in-scope thesis
  classified ocr_needed (the corpus-wide ocr_needed file, t144, is outside the scope). No thesis was OCR'd; t1390 has no
  Unicode mapping and stays flagged.
- Excerpt repair (ops/relabel/repair_2026-10-30.csv, changed = True): 85 excerpts, all in scope (18.2% of 468).
  Reasons (overlapping): legacy font encoding 84 (private-use tone marks 50, Latin-1 stand-ins 23, control-byte
  stand-ins 17); failed chapter detection / blind cut 32 -> 1 after repair (t1390); id collision 4.
- "~70 PDFs" in older notes is the approximate corpus-wide figure; use 84 of 468 for the paper.

## N1 - archetype significance (generated 2026-11-30T01:44:38+07:00 by ops/scripts/archetype_significance.py; corpus_version 3; N = 468)

Pairs across dimensions (injection-mould methods folded), support n_ab >= 10; one-sided hypergeometric test, Benjamini-Hochberg over all 137 tested pairs.

| kind | tested (n>=10) | lift > 1 | lift > 1 and q < 0.05 |
|---|---:|---:|---:|
| topicsxmethods | 36 | 36 | 35 |
| topicsxtriz | 24 | 23 | 19 |
| methodsxtriz | 77 | 74 | 59 |
| all | 137 | 133 | 113 |

Fig. 3 pairs: 15 plotted, 15 with q < 0.05; max q among plotted 0.011

- methodsxtriz: feedback-and-process-control + 23: n=52 expected=8.3 lift=6.24 p=2.6e-51 q=3.5e-49
- methodsxtriz: MOULD + 26: n=39 expected=6.3 lift=6.20 p=1.1e-32 q=3.7e-31
- methodsxtriz: mechanical-design-and-prototyping + 15: n=38 expected=14.5 lift=2.62 p=9.8e-12 q=4e-11
- methodsxtriz: survey-and-user-evaluation + 1: n=34 expected=18.2 lift=1.86 p=5.5e-06 q=1.1e-05
- methodsxtriz: data-communications-and-telemetry + 1: n=32 expected=16.5 lift=1.94 p=3.1e-06 q=6.4e-06
- topicsxmethods: industrial-equipment-production + MOULD: n=38 expected=5.5 lift=6.90 p=3.3e-34 q=1.5e-32
- topicsxmethods: household-personal-products + MOULD: n=25 expected=2.8 lift=9.08 p=1e-25 q=2.8e-24
- topicsxmethods: electric-power-energy + power-electronic-conversion: n=22 expected=2.7 lift=8.17 p=7e-20 q=6.9e-19
- topicsxmethods: engineering-technical-education + sensing-and-data-acquisition: n=21 expected=13.0 lift=1.61 p=0.0083 q=0.011
- topicsxmethods: machine-tools-maintenance + machining-cutting-and-tooling: n=18 expected=1.3 lift=14.04 p=4.5e-22 q=7.8e-21
- topicsxtriz: industrial-equipment-production + 26: n=36 expected=7.7 lift=4.70 p=2.6e-22 q=5e-21
- topicsxtriz: industrial-equipment-production + 35: n=33 expected=12.4 lift=2.65 p=1.6e-10 q=5.3e-10
- topicsxtriz: engineering-technical-education + 1: n=32 expected=20.9 lift=1.53 p=0.0018 q=0.0026
- topicsxtriz: polymers-rubber-composites + 35: n=21 expected=5.1 lift=4.11 p=5.9e-13 q=3e-12
- topicsxtriz: household-personal-products + 26: n=20 expected=3.8 lift=5.22 p=4e-13 q=2.2e-12

## N2 - same-department share of the 5 nearest neighbours (generated 2026-11-30T02:28:16+07:00 by ops/scripts/dept_neighbours.py; corpus_version 3; N = 468)

Label sets: all = topics + methods + TRIZ (paper Fig. 2 text); no_topics = methods + TRIZ.

| label set | overall share | chance | ratio |
|---|---:|---:|---:|
| all | 0.618 | 0.206 | 2.99 |
| no_topics | 0.585 | 0.206 | 2.84 |
| topics | 0.561 | 0.206 | 2.72 |
| methods | 0.595 | 0.206 | 2.89 |
| triz | 0.377 | 0.206 | 1.83 |

| department | n | chance | all | ratio all | no_topics | ratio no_topics |
|---|---:|---:|---:|---:|---:|---:|
| Mechanical | 137 | 0.291 | 0.750 | 2.6 | 0.734 | 2.5 |
| Electronics | 136 | 0.289 | 0.607 | 2.1 | 0.634 | 2.2 |
| IPTM | 61 | 0.128 | 0.407 | 3.2 | 0.321 | 2.5 |
| Civil & Env. | 39 | 0.081 | 0.687 | 8.4 | 0.626 | 7.7 |
| Industrial | 36 | 0.075 | 0.417 | 5.6 | 0.350 | 4.7 |
| Electrical | 30 | 0.062 | 0.507 | 8.2 | 0.367 | 5.9 |
| Welding | 29 | 0.060 | 0.752 | 12.5 | 0.676 | 11.3 |

## N3 - strength split by department and normalised for size (generated 2026-11-30T04:18:39+07:00 by ops/scripts/dept_strength.py; corpus_version 3; N = 468)

S recomputed here matches ops/scores/connectedness.csv (max abs diff 0.0000). mean_in = S_in/(n_d-1), mean_out = S_out/(N-n_d), mean_all = (mean_in+mean_out)/2. Periphery = bottom 46 theses of the corpus.

| department | n | med S | med S_in | med S_out | med mean_in | med mean_out | med mean_all | periph S | periph norm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mechanical | 137 | 31.1 | 12.8 | 14.0 | 0.094 | 0.042 | 0.074 | 6 | 9 |
| Electronics | 136 | 31.7 | 14.9 | 16.3 | 0.110 | 0.049 | 0.081 | 5 | 6 |
| IPTM | 61 | 28.9 | 4.8 | 21.2 | 0.079 | 0.052 | 0.073 | 8 | 10 |
| Civil & Env. | 39 | 18.8 | 5.1 | 12.2 | 0.135 | 0.028 | 0.085 | 14 | 13 |
| Industrial | 36 | 22.0 | 3.4 | 18.4 | 0.098 | 0.043 | 0.071 | 11 | 8 |
| Electrical | 30 | 31.8 | 5.8 | 25.6 | 0.201 | 0.058 | 0.129 | 1 | 0 |
| Welding | 29 | 26.0 | 7.3 | 17.5 | 0.261 | 0.040 | 0.143 | 1 | 0 |

Spearman rho between department size and department median (7 departments):

- S: rho = 0.21, p = 0.645
- S_in: rho = 0.36, p = 0.432
- S_out: rho = -0.46, p = 0.294
- mean_in: rho = -0.75, p = 0.052
- mean_out: rho = 0.04, p = 0.939
- mean_all: rho = -0.54, p = 0.215

Periphery overlap between S and normalised score: 31 of 46

## N5 - TRIZ on education and administration theses (counted 2026-11-30 from ops/label_graph.json and cross_model_check.load_dir/load_p3; corpus_version 3)

| topic | theses | with >=1 TRIZ | mean principles | TRIZ #1 | top methods |
|---|---:|---:|---:|---:|---|
| engineering-technical-education | 70 | 69 | 2.09 | 32 | power-electronic-conversion 22, sensing-and-data-acquisition 21, mechanical-design-and-prototyping 18, motor-motion-and-positioning 17 |
| academic-learning-administration | 20 | 19 | 1.35 | 13 | survey-and-user-evaluation 14, multimedia-and-elearning 12, database-and-web-systems 10 |

- Corpus: 14 of 468 theses have no TRIZ principle. TRIZ #1 is on 140 theses; 45 of them are education/administration theses (90 theses, 19% of the corpus).
- Cross-model (50-thesis sample): TRIZ applicable Sonnet 82% vs p3 98%; 8 disagreements, all "p3 applies, Sonnet none": t1046, t1148, t1167 (administration), t1354, t1380, t1429 (education), t1511, t1544. Only 2 of 8 are education/administration; the sample has 6 such theses, Sonnet assigned TRIZ to 4.

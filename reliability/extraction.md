# Extraction quality

Text was extracted with pdftotext and PyMuPDF (`scripts/labeling/extract_text.py`), cut into chapter excerpts (`extract_sections.py`) and repaired deterministically where a PDF used a legacy Thai font encoding (`repair_excerpts.py`, `common.normalise_thai`). No thesis in the 468-thesis scope needed OCR. The excerpts themselves are not released (they are thesis text).

## Excerpt repair (reproduced from `data/run_logs/excerpt_repair.csv` by `scripts/paper_extras.py`)

- triage status of the 468 theses: text_noisy 1, text_ok 467
- excerpts changed by the deterministic repair: 85 (18.2%)
- of these with a legacy Thai font encoding: 84 (18% of 468); 83 detected in the source text, 1 only inside the excerpt
- by encoding (source-text detection, overlapping): private-use tone marks 50, Latin-1 stand-ins 23, control-byte stand-ins 17; id collisions fixed 4
- chapter detection fell back to a blind cut: 32 before repair, 1 after

Counting note: the 84 theses are the repaired excerpts with a legacy-font defect found either in the source text or only inside the excerpt (one thesis, t1332). The split by encoding uses the source-text detection, so its three counts overlap and cover 83 theses.

## Metadata completeness (N4, `scripts/metadata_completeness.py`)

Fields that could not be read were left empty rather than guessed. Author and advisor names are not released; `data/theses.csv` keeps only whether they were recorded.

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

## Extraction scope note (R2.1a, as recorded in the vault)

- Triage (ops/triage_manifest.csv, ids in ops/label_graph.json): text_ok 467, text_noisy 1 (t1390); no in-scope thesis
  classified ocr_needed (the corpus-wide ocr_needed file, t144, is outside the scope). No thesis was OCR'd; t1390 has no
  Unicode mapping and stays flagged.
- Excerpt repair (ops/relabel/repair_2026-10-30.csv, changed = True): 85 excerpts, all in scope (18.2% of 468).
  Reasons (overlapping): legacy font encoding 84 (private-use tone marks 50, Latin-1 stand-ins 23, control-byte
  stand-ins 17); failed chapter detection / blind cut 32 -> 1 after repair (t1390); id collision 4.
- "~70 PDFs" in older notes is the approximate corpus-wide figure; use 84 of 468 for the paper.

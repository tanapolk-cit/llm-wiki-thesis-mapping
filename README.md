# LLM-Wiki innovation mapping of a thesis corpus: data, prompts and code

This repository holds the prompts, locked codebook, labels (with rationales and quotes), analysis scripts and detailed
reliability results for the paper below. Every number in the paper can be recomputed from the files here with one
command.

> Sageemas Na Wichian and Tanapol Kosolwattana. "LLM-Wiki-Based Innovation Mapping for Institutional Thesis
> Knowledge Management." DASA'26 (paper #1571378569). See `CITATION.cff`.

The corpus is 468 undergraduate theses from seven departments of the College of Industrial Technology, King
Mongkut's University of Technology North Bangkok (KMUTNB), academic years 2013-2015 (`corpus_version` 3).

## 1. Exact setup

Values are read from `data/run_manifest.json` and `data/config.yaml`.

| item | value |
|---|---|
| Labelling model | GPT-5.6 Sol (OpenAI, `gpt-5.6-sol`), same model for all three steps |
| Interface | Codex CLI `codex-cli 0.144.4`, `codex exec`, reasoning effort `medium`, 4 calls in parallel |
| Steps | p1 open coding (466 theses with an excerpt), p2 codebook induction (one call per dimension over the pooled p1 phrases to design the clusters, then calls that map phrases to them; human review and lock), p3 label assignment (468 theses) |
| Order | theses processed in a fixed random order, seed `20261029` (`seed_worklist`) |
| Re-run sample | 50 theses, seed `20261030` (`seed_p4`); labelled again by the same model with the p3 prompt in a different order (p4) and by a second model |
| Second model | Claude Sonnet 5.5 (Anthropic, `claude-sonnet-5-5`), Claude CLI without tools, same prompt, excerpts and codebook |
| Expert-review drafts | GPT-6.2 Sol (OpenAI), used through ChatGPT; the same model family as the labelling model (see `reliability/expert_review/method.md`) |
| Codebook | locked 2026-10-29T23:42:00+07:00, sha256 `e84246235ecf73d68fb61e69b1312c6537e9842b92d9cfe38e507333a13ac11d` (`codebook/LOCKED`; `reproduce_all.py` re-hashes it) |
| Corpus | `corpus_version` 3, N = 468 |
| Quote check | a quote must occur in the excerpt (after whitespace normalisation); otherwise fuzzy match >= `evidence_fuzzy_min` 0.90 passes with a warning |

A 10-thesis pilot (recorded under `pilot` in the manifest) tested the prompts with another model and its own codebook;
none of its labels are used.

## 2. Pipeline

```
PDF --pdftotext / PyMuPDF--> text --legacy Thai font repair--> chapter excerpt --> Markdown note per thesis
    --p1 open coding (phrases + quotes)--> p2 codebook induction --human review, lock--> codebook (sha256)
    --p3 label assignment: 1-3 topics, 1-4 methods, 0-3 TRIZ principles, each with a rationale and a verbatim quote
      (validator rejects labels outside the codebook and quotes not found in the excerpt; the thesis is relabelled)
    --> labels.csv / label_graph.json --deterministic scripts, no embeddings, no model calls--> all measures
```

Relatedness between two theses is the Jaccard overlap of their label sets. Strength, lift, archetype tests,
neighbour shares and chi-square tests are computed from the labels only.

## 3. Reproduce the numbers

Python 3.10. From the repository root:

```
python -m venv .venv
.venv\Scripts\activate            (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/reproduce_all.py
```

`reproduce_all.py` deletes and rewrites `results/reproduced/`, runs the ten analysis scripts in order, then prints one
PASS/FAIL line per check (ASCII only) and writes `results/reproduced/check_report.md`:

- **File checks:** every regenerated result file (`archetype_significance.csv`, `dept_strength.csv`,
  `connectedness.csv`, `numbers_v2.md`, `numbers_tables_v2.md`, sections N1-N4 of `numbers_revision.md`,
  `expert_review_scores.md`, the consistency tables) must equal the committed file, ignoring only the
  "generated at" line. The codebook hash and the label graph are also checked against the released files.
- **Paper checks:** each number in the paper text is compared with the regenerated value at the precision the paper
  prints (numbers the paper gives as "about" allow 10%).

It takes about two minutes. The figures of the paper are regenerated too (`results/reproduced/*.png|pdf`).

The analysis scripts are copies of the project's own scripts. Only their imports and input/output paths were
changed, so they read `data/` instead of the private vault; `scripts/PORTING.md` lists every changed line.
`data_io.py` loads the released files. `consistency.py` and `paper_extras.py` were written for this release to
recompute numbers that the project computed inline.

## 4. Paper-number map

| paper | numbers | file in this repository | script |
|---|---|---|---|
| Methods (cost) | about 30 s, 46,000 input and 2,000 output tokens per thesis | `results/cost.md` | `paper_extras.py` (from `data/run_logs/codex_log.csv`) |
| Methods (codebook audit) | 51 of 75 labels kept | `reliability/codebook_audit/codebook_audit.md`, `reliability/expert_review/expert_review_scores.md` | `score_expert_review.py` |
| Validation: extraction | no OCR; 84 theses (18%) with legacy Thai fonts; keywords 38%, English title 12% not extracted | `reliability/extraction.md` | `paper_extras.py`, `metadata_completeness.py` |
| Validation: quotes | 3,442 quotes, 16 near-verbatim | `reliability/quotes.md` | `paper_extras.py` |
| Validation: consistency | kappa 0.84 / 0.96 / 0.76 (re-run), 0.78 / 0.89 / 0.58 (second model); 8 theses | `reliability/consistency/consistency.md` | `consistency.py` |
| Validation: expert | 92% topics, 91% methods, TRIZ applicability 31 of 40, shared principle 16 of 30 | `reliability/expert_review/expert_review_scores.md` | `score_expert_review.py` |
| Table I (departments) | theses per department and cohort; most frequent topic (%) | `results/numbers_tables_v2.md` (Table III v2) | `paper_tables_v2.py` |
| Table II (labels) | top-5 labels per dimension, % of each cohort | `results/numbers_tables_v2.md` (Table I v2) | `paper_tables_v2.py` |
| Fig. 1, graph text | 35 topics, 40 methods, 34 TRIZ; 1.32 / 2.90 / 2.13 per thesis; 109 hubs; 2,974 edges | `results/paper_extras.md`, `results/numbers_tables_v2.md` | `paper_extras.py`, `paper_tables_v2.py` |
| Department profile | 62% same-department neighbours (chance 21%); 47 / 62 / 54% by cohort; 59% with method + TRIZ labels only; Welding 75%, Mechanical 75%, Electronics 61% | `results/numbers_revision.md` (N2), `results/numbers_tables_v2.md` | `dept_neighbours.py`, `paper_tables_v2.py` |
| Department profile | injection mould 1/13, 26/85, 19/39 Mechanical theses | `results/numbers_v2.md` (Fig. 3 b) | `paper_figures_v2.py` |
| Label distribution | Mechanical 16% to 32% of the cohort; chi-square within department p = 0.32 (topics), 0.23 (TRIZ), 0.018 (methods), Mechanical methods p < 0.001 | `results/numbers_v2.md` (Cohort tests) | `paper_figures_v2.py` |
| Label distribution | power electronics 22 of 70; 19 of 20; TRIZ #1 45 of 140 | `results/paper_extras.md` (N5), `results/numbers_revision.md` (N5) | `paper_extras.py` |
| Archetypes, Fig. 2 | 137 pairs tested, 113 archetypes; all plotted pairs significant; cohort shares | `results/archetypes.md`, `results/archetype_significance.csv`, `results/numbers_tables_v2.md` | `archetype_significance.py`, `paper_tables_v2.py` |
| Connectedness, Fig. 3 | strength and periphery per department; mean overlap 0.23 / 0.19 / 0.10 / 0.14; Civil 0.02-0.06 to others; Mechanical 0.22 in 2015 | `results/numbers_tables_v2.md` (Fig. connectedness, Table IV v2), `results/numbers_revision.md` (N3) | `paper_tables_v2.py`, `dept_strength.py` |
| Connectedness | TRIZ #1 and sensing as a share of the labels shared by Electrical and Electronics theses | `results/paper_extras.md` (bridges) | `paper_extras.py` |
| Limitations | 14 of 468 theses without TRIZ; 18% vs 2% in the sample | `results/paper_extras.md`, `reliability/consistency/consistency.md` | `paper_extras.py`, `consistency.py` |

Results that did not fit in the paper: all 137 tested label pairs (`results/archetypes.md`), the same-department
neighbour share per label set and department (N2), size-normalised strength (N3, `results/dept_strength.csv`), the
stratified chi-square per department and dimension (`results/numbers_v2.md`), TRIZ on education and administration
theses (N5), the TRIZ applicability Cohen kappa 0.08 / Gwet AC1 0.71 and principle precision / recall / F1 of the
expert review, the verdicts the expert changed, and the codebook audit per label.

## 5. File map

```
prompts/        p1 open coding, p2 codebook induction (schema_p2 = clusters, schema_p2_map = phrase mapping),
                p3 assignment (also used for the p4 re-run), JSON output schemas
codebook/       topics.md, methods.md (definitions, include/exclude rules, examples), raw_to_canonical.csv,
                codebook_check.md, LOCKED (sha256 + time)
triz/           the 40-principle TRIZ reference given to the model
data/
  theses.csv    id, Thai and English title, faculty, department, program, years, extraction status, keywords,
                whether authors/advisors were recorded (names are not released)
  labels.csv    one row per label: id, dimension, label, rationale, design_decision (TRIZ), evidence (verbatim quote)
  label_graph.json   thesis -> labels, label -> theses (the input of every analysis)
  model_outputs/     p1, p3 (= labels.csv), p4 and second-model answers as JSONL, one answer per line;
                     status_*.csv = validator result per thesis (n_warn = near-verbatim quotes)
  run_logs/     codex_log.csv and sonnet_log.csv (seconds and tokens per call), excerpt_repair.csv (repair reasons)
  run_manifest.json  models, settings, seeds, prompt / codebook / script hashes, times
  config.yaml   project configuration (the relabel block holds the labelling settings)
reliability/    extraction, quotes, consistency/, expert_review/, codebook_audit/
results/        committed results (CSV and Markdown), figures/, cost.md, archetypes.md, paper_extras.md
scripts/        analysis scripts (run from the released data), reproduce_all.py, PORTING.md
scripts/labeling/   labelling-side scripts, unmodified copies (need the PDFs and excerpts; not runnable here)
```

Thesis ids are `t` + the numeric prefix of the source PDF.

## 6. What is not included

- **Thesis texts.** The PDFs, the extracted text and the chapter excerpts the model read are not released, because
  the theses belong to their authors. Each label keeps one short verbatim quote as evidence. The PDFs can be
  requested from the KMUTNB library by thesis title (`data/theses.csv`).
- **Names.** Student and advisor names are removed from all files. Three English titles in `data/theses.csv`
  (t1123, t1163, t1270) held a person's name because of an extraction error; they are replaced by a marker (they
  still count as extracted in the N4 table, as in the paper). The expert reviewer is not named.
- **Thesis notes and per-thesis scores.** The full Markdown notes of the knowledge base, and the per-thesis
  quality / novelty scores of an unvalidated evaluation layer that is not part of the paper, are not released.

## 7. Limitations of this release

- The labelling step needs the model and the excerpts, so it cannot be re-run from this repository alone. The prompts,
  schemas, codebook, validator and runner (`scripts/labeling/`) are included so the procedure can be inspected and
  applied to another corpus. Everything after labelling can be re-run here.
- Model answers can differ between runs. The p4 re-run and the second-model run measure this; their answers are in
  `data/model_outputs/`.
- The expert saw the AI drafts before deciding (`reliability/expert_review/method.md`).

## Licence

- Code (`scripts/`): MIT License, see `LICENSE`.
- Data and text (everything else): CC BY 4.0, see `LICENSE-data`. The short verbatim thesis quotes and Thai titles
  stay the work of the thesis authors and are not relicensed.

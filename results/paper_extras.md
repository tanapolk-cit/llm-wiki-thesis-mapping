# Extra counts quoted in the paper

corpus_version 3; N = 468.

## Quote verification

- evidence quotes: 3442 (468 theses); verbatim 3426; near-verbatim 16
- near-verbatim threshold (config): `evidence_fuzzy_min: 0.90        # fallback match ratio -> pass with warning`

## Extraction

- triage status of the 468 theses: text_noisy 1, text_ok 467
- excerpts changed by the deterministic repair: 85 (18.2%)
- of these with a legacy Thai font encoding: 84 (18% of 468); 83 detected in the source text, 1 only inside the excerpt
- by encoding (source-text detection, overlapping): private-use tone marks 50, Latin-1 stand-ins 23, control-byte stand-ins 17; id collisions fixed 4
- chapter detection fell back to a blind cut: 32 before repair, 1 after

## Thesis-label graph

- distinct labels: topics 35, methods 40, TRIZ principles 34 (109 label hubs)
- labels per thesis: topics 1.32, methods 2.90, TRIZ 2.13
- thesis-label edges: 2974
- theses without a TRIZ principle: 14

## N5 - TRIZ on education and administration theses

| topic | theses | with >=1 TRIZ | mean principles | TRIZ #1 | top methods |
|---|---:|---:|---:|---:|---|
| engineering-technical-education | 70 | 69 | 2.09 | 32 | power-electronic-conversion 22, sensing-and-data-acquisition 21, mechanical-design-and-prototyping 18, motor-motion-and-positioning 17, feedback-and-process-control 13 |
| academic-learning-administration | 20 | 19 | 1.35 | 13 | survey-and-user-evaluation 14, multimedia-and-elearning 12, database-and-web-systems 10, authentication-and-access-control 7, process-improvement-and-work-study 1 |

- TRIZ #1 is on 140 theses; 45 of them are education/administration theses (90 theses, 19% of the corpus).

## Cross-department bridges

Over all pairs of theses from two departments: share of the shared labels that are TRIZ #1 or sensing-and-data-acquisition (computed for this release; the paper rounds these).

- Electrical x Electronics: TRIZ #1 15.0%, sensing & data acquisition 10.7% of shared labels
- Electronics x Information: TRIZ #1 20.8%, sensing & data acquisition 8.0% of shared labels

## Cost (Codex CLI, gpt-5.6-sol, reasoning effort medium)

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

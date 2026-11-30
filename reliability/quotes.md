# Quote verification

Every label (and the one-sentence core improvement of each thesis) comes with a verbatim quote from the excerpt the model read. The validator (`scripts/labeling/relabel_validate.py`, `relabel_common.evidence_match`) accepts a quote if it occurs in the excerpt after whitespace normalisation, or with all whitespace removed (pdftotext splits Thai vowels with spaces). Otherwise it tries a fuzzy window match; a ratio of at least `evidence_fuzzy_min` passes with a warning (Thai combining marks may be re-ordered). Anything else is rejected and the thesis is labelled again.

## Counts (reproduced by `scripts/paper_extras.py` from `data/model_outputs/p3/` and `status_p3.csv`)

- evidence quotes: 3442 (468 theses); verbatim 3426; near-verbatim 16
- near-verbatim threshold (config): `evidence_fuzzy_min: 0.90        # fallback match ratio -> pass with warning`

Value recorded in the vault when the paper was written (`paper/numbers.md`):

    - evidence quotes 3442, fuzzy 16 (>= 0.9); sensitivity rho min 0.9776 mean 0.9960 over 16 configs

The near-verbatim quotes are listed per thesis in `data/model_outputs/status_p3.csv` (`n_warn`, `messages`).

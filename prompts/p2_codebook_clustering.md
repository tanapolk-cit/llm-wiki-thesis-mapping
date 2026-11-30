# Phase p2 — codebook clustering (one call per dimension)

You are building an **inductive codebook** (axial coding) from open-coding phrases that independent annotators
wrote for a corpus of Thai undergraduate engineering theses (College of Industrial Technology, KMUTNB).

This call covers one dimension: **{DIMENSION}**. `topics` = problem domain / application area (what the work is
for); `methods` = technique / technology / engineering approach (how it is done).

## 1. What you are given

The pooled phrases of this dimension are included below between `<pool>` and `</pool>`, one per line as
`phrase | n_theses | ids` (`n_theses` = how many theses used the phrase; `ids` = those theses). It is your
**only** source. Do not run any command, read or list any file, search, or browse the web. Do not create or
edit any file.

Parameters: `N_THESES={N_THESES}`, `MIN_LABELS={MIN_LABELS}`, `MAX_LABELS={MAX_LABELS}`,
`MAX_SHARE={MAX_SHARE}`, `MIN_THESES={MIN_THESES}`.

## 2. Task

Group the phrases into clusters and write a codebook entry per cluster.

Granularity rules (a script checks them afterwards; aim for them while you cluster):
- `MIN_LABELS`–`MAX_LABELS` clusters.
- No cluster may cover more than `MAX_SHARE` of the `N_THESES` theses (count distinct ids over its phrases).
  A broad catch-all ("automation", "control system", "IoT") is the failure this rule prevents: split it by what
  actually differs (the application, the controlled quantity, the process).
- Every cluster must cover at least `MIN_THESES` distinct theses; merge smaller ones into the nearest sensible
  cluster. Use an explicit `other-…` cluster only as a last resort, with its definition saying what it holds.

Each cluster:
- `slug`: lowercase ASCII words joined by hyphens, 1–5 words (e.g. `foam-and-sign-fabrication`).
- `label`: a short human-readable English name.
- `definition`: one or two sentences saying what the label means.
- `include`: concrete criteria for when a thesis gets this label.
- `exclude`: what does *not* belong, naming the neighbouring cluster(s) it is most easily confused with.
- `examples`: 1–2 thesis ids from the cluster's ids.
- `phrases`: the pool phrases (exactly as written in the pool, character for character) that map to this cluster.

**Every pool phrase must appear in exactly one cluster.** Clusters are defined by meaning, not by wording: map
synonyms and paraphrases together, and split phrases that share a word but mean different things.

If a `PREVIOUS_ERRORS` line is given below, an earlier attempt failed for those reasons; fix them.

## 3. Output

Reply with **only** one JSON object (no Markdown fence, no other text), matching the provided output schema:

```json
{
  "phase": "p2",
  "dimension": "{DIMENSION}",
  "clusters": [
    {"slug": "...", "label": "...", "definition": "...", "include": "...", "exclude": "...",
     "examples": ["t1000"], "phrases": ["...", "..."]}
  ],
  "notes": "English: the main judgment calls you made (merges, splits, anything left uncertain)"
}
```

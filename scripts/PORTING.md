# Porting log

Each analysis script in `scripts/` is a copy of the vault script of the same name (`ops/scripts/`).
Only the lines below were changed (imports and input/output paths). Everything else is byte-identical.
`scripts/labeling/` holds unmodified copies of the labelling-side scripts.

| file | original | released |
|---|---|---|
| `scoring_core.py` | `scoring.load_graph reads ops/label_graph.json` | `data_io.load_graph reads data/label_graph.json` |
| `paper_style.py` | `OUT = REPO_ROOT / "paper"` | `OUT = results/reproduced` |
| `paper_style.py` | `cb = parse_codebook(codebook_dir(False))` | `cb = parse_codebook(CODEBOOK_DIR)` |
| `paper_figures_v2.py` | `from common import iter_theses` | `from data_io import iter_theses` |
| `paper_figures_v2.py` | `from relabel_checks import chi2_sf, chi2_table` | `from stats_core import chi2_sf, chi2_table` |
| `paper_figures_v2.py` | `from relabel_common import now` | `from data_io import now` |
| `paper_figures_v2.py` | `from scoring import jaccard, load_graph, similarity` | `from scoring_core import jaccard, load_graph, similarity` |
| `paper_figures_v2.py` | `from paper_assets import INK, INK2, OUT, names` | `from paper_style import INK, INK2, OUT, names` |
| `paper_tables_v2.py` | `from common import REPO_ROOT, iter_theses` | `from data_io import OUT as _RO, iter_theses` |
| `paper_tables_v2.py` | `from paper_assets import INK, INK2, OUT, names, tex` | `from paper_style import INK, INK2, OUT, names, tex` |
| `paper_tables_v2.py` | `from relabel_common import now` | `from data_io import now` |
| `paper_tables_v2.py` | `from scoring import jaccard, load_graph` | `from scoring_core import jaccard, load_graph` |
| `paper_tables_v2.py` | `(REPO_ROOT / "ops/scores/connectedness.csv")` | `(_RO / "connectedness.csv")` |
| `paper_tables_v2.py` | `from paper_assets import layout` | `from paper_style import layout` |
| `paper_tables_v2.py` | `from paper_assets import place_labels` | `from paper_style import place_labels` |
| `paper_tables_v2.py` | `from matplotlib.collections import LineCollection` | `from matplotlib.collections import LineCollection` |
| `connectedness.py` | `from common import REPO_ROOT` | `from data_io import OUT` |
| `connectedness.py` | `from scoring import load_graph, connectedness` | `from scoring_core import load_graph, connectedness` |
| `connectedness.py` | `outdir = REPO_ROOT / "ops" / "scores"` | `outdir = OUT` |
| `archetype_significance.py` | `from common import REPO_ROOT, iter_theses  # noqa: E402` | `from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402` |
| `archetype_significance.py` | `GRAPH = REPO_ROOT / "ops" / "label_graph.json"` | `GRAPH = REPO_ROOT / "data" / "label_graph.json"` |
| `archetype_significance.py` | `MD_OUT = REPO_ROOT / "paper" / "revision" / "numbers_revision.md"` | `MD_OUT = OUT / "numbers_revision.md"` |
| `archetype_significance.py` | `CSV_OUT = REPO_ROOT / "ops" / "scores" / "archetype_significance.csv"` | `CSV_OUT = OUT / "archetype_significance.csv"` |
| `dept_neighbours.py` | `from common import REPO_ROOT, iter_theses  # noqa: E402` | `from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402` |
| `dept_neighbours.py` | `GRAPH = REPO_ROOT / "ops" / "label_graph.json"` | `GRAPH = REPO_ROOT / "data" / "label_graph.json"` |
| `dept_neighbours.py` | `MD_OUT = REPO_ROOT / "paper" / "revision" / "numbers_revision.md"` | `MD_OUT = OUT / "numbers_revision.md"` |
| `dept_strength.py` | `from common import REPO_ROOT, iter_theses  # noqa: E402` | `from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402` |
| `dept_strength.py` | `GRAPH = REPO_ROOT / "ops" / "label_graph.json"` | `GRAPH = REPO_ROOT / "data" / "label_graph.json"` |
| `dept_strength.py` | `MD_OUT = REPO_ROOT / "paper" / "revision" / "numbers_revision.md"` | `MD_OUT = OUT / "numbers_revision.md"` |
| `dept_strength.py` | `CSV_OUT = REPO_ROOT / "ops" / "scores" / "dept_strength.csv"` | `CSV_OUT = OUT / "dept_strength.csv"` |
| `dept_strength.py` | `CONN = REPO_ROOT / "ops" / "scores" / "connectedness.csv"` | `CONN = OUT / "connectedness.csv"` |
| `metadata_completeness.py` | `from common import iter_theses  # noqa: E402  project frontmatter parser (no PyYAML depend` | `from data_io import OUT as _RO, iter_theses  # noqa: E402  released data/theses.csv` |
| `metadata_completeness.py` | `OUT = ROOT / "paper" / "revision" / "numbers_revision.md"` | `OUT = _RO / "numbers_revision_N4.md"` |
| `score_expert_review.py` | `main(): read ticks from the annotated PDF booklet` | `load_rows(): read expert_review_marks.csv + draft_judgments.csv` |

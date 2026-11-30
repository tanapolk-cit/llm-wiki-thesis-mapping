"""N1 (paper revision, Reviewer 2: archetypes with lift > 1 but "no minimum support or significance test").

Same pair definition as paper_tables_v2.fig_archetype_trends (Fig. 3): label pairs across two dimensions
(topic x method, topic x TRIZ, method x TRIZ) counted over the whole corpus, with the four injection-mould methods
folded into one label (MOULD). For every pair with support n_ab >= MIN_N, a one-sided hypergeometric test asks
whether the pair co-occurs more often than chance (P[X >= n_ab], X ~ Hypergeom(N, n_a, n_b)); p-values are
Benjamini-Hochberg corrected over all tested pairs of all three kinds. Reports how many pairs are significant and
whether the 15 pairs plotted in Fig. 3 (top 5 per kind by summed cohort share, lift > 1, n >= 10) are.

Writes ops/scores/archetype_significance.csv and appends section N1 to paper/revision/numbers_revision.md.
Read-only over the labels; ASCII-only stdout.  Usage: python ops/scripts/archetype_significance.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

from scipy.stats import hypergeom

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402
from paper_figures_v2 import MOULD, YEARS  # noqa: E402

MIN_N = 10
ALPHA = 0.05
KINDS = [("topics", "methods"), ("topics", "triz"), ("methods", "triz")]
GRAPH = REPO_ROOT / "data" / "label_graph.json"
CSV_OUT = OUT / "archetype_significance.csv"
MD_OUT = OUT / "numbers_revision.md"


def folded(r: dict, dim: str) -> list:
    vals = [v for v in r[dim] if v and v != "none"]
    if dim != "methods":
        return vals
    ms = [m for m in vals if m not in MOULD]
    return ms + (["MOULD"] if any(m in MOULD for m in vals) else [])


def bh(ps: list[float]) -> list[float]:
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    q = [0.0] * m
    prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, ps[i] * m / rank)
        q[i] = prev
    return q


def main() -> None:
    g = json.loads(GRAPH.read_text(encoding="utf-8"))
    th = g["theses"]
    cv = g.get("corpus_version")
    N = len(th)
    year = {}
    for _p, fm, _l, _b in iter_theses():
        if fm and fm.get("id") in th:
            year[fm["id"]] = str(fm.get("academic_year_ce") or "")
    by = {y: [t for t in th if year.get(t) == y] for y in YEARS}

    rows = []
    plotted = set()
    for a, b in KINDS:
        ca = Counter(v for t in th for v in folded(th[t], a))
        cb = Counter(v for t in th for v in folded(th[t], b))
        cp = Counter((u, v) for t in th for u in folded(th[t], a) for v in folded(th[t], b))
        share = {p: sum(100 * sum(1 for t in by[y] if p[0] in folded(th[t], a) and p[1] in folded(th[t], b))
                        / max(len(by[y]), 1) for y in YEARS) for p in cp}
        cand = [p for p in cp if cp[p] >= MIN_N and cp[p] * N / (ca[p[0]] * cb[p[1]]) > 1]
        plotted |= {(a, b) + p for p in sorted(cand, key=lambda p: (-share[p], p))[:5]}
        for p, n_ab in cp.items():
            if n_ab < MIN_N:
                continue
            n_a, n_b = ca[p[0]], cb[p[1]]
            rows.append({"kind": f"{a}x{b}", "a": p[0], "b": p[1], "n_ab": n_ab, "n_a": n_a, "n_b": n_b,
                         "expected": n_a * n_b / N, "lift": n_ab * N / (n_a * n_b),
                         "p": float(hypergeom.sf(n_ab - 1, N, n_a, n_b)), "plotted": (a, b) + p})
    qs = bh([r["p"] for r in rows])
    for r, q in zip(rows, qs):
        r["q"] = q
        r["in_fig3"] = r.pop("plotted") in plotted

    rows.sort(key=lambda r: (r["kind"], r["p"]))
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# corpus_version", cv, "N", N, "min_n", MIN_N, "test", "one-sided hypergeometric, BH over all rows"])
        w.writerow(["kind", "a", "b", "n_ab", "n_a", "n_b", "expected", "lift", "p", "q_bh", "in_fig3"])
        for r in rows:
            w.writerow([r["kind"], r["a"], r["b"], r["n_ab"], r["n_a"], r["n_b"], f"{r['expected']:.2f}",
                        f"{r['lift']:.3f}", f"{r['p']:.3g}", f"{r['q']:.3g}", int(r["in_fig3"])])

    lift1 = [r for r in rows if r["lift"] > 1]
    sig = [r for r in lift1 if r["q"] < ALPHA]
    fig = [r for r in rows if r["in_fig3"]]
    fig_sig = [r for r in fig if r["q"] < ALPHA]
    lines = ["", f"## N1 - archetype significance (generated {dt.datetime.now().astimezone().isoformat(timespec='seconds')}"
             f" by ops/scripts/archetype_significance.py; corpus_version {cv}; N = {N})", "",
             f"Pairs across dimensions (injection-mould methods folded), support n_ab >= {MIN_N}; one-sided hypergeometric "
             f"test, Benjamini-Hochberg over all {len(rows)} tested pairs.", "",
             "| kind | tested (n>=10) | lift > 1 | lift > 1 and q < 0.05 |", "|---|---:|---:|---:|"]
    for a, b in KINDS:
        k = f"{a}x{b}"
        lines.append(f"| {k} | {sum(r['kind'] == k for r in rows)} | {sum(r['kind'] == k for r in lift1)} | "
                     f"{sum(r['kind'] == k for r in sig)} |")
    lines += [f"| all | {len(rows)} | {len(lift1)} | {len(sig)} |", "",
              f"Fig. 3 pairs: {len(fig)} plotted, {len(fig_sig)} with q < 0.05; max q among plotted "
              f"{max((r['q'] for r in fig), default=float('nan')):.3g}", ""]
    lines += [f"- {r['kind']}: {r['a']} + {r['b']}: n={r['n_ab']} expected={r['expected']:.1f} lift={r['lift']:.2f} "
              f"p={r['p']:.2g} q={r['q']:.2g}" for r in sorted(fig, key=lambda r: (r['kind'], -r['n_ab']))]
    with MD_OUT.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"tested {len(rows)} lift>1 {len(lift1)} significant {len(sig)}; fig3 plotted {len(fig)} significant {len(fig_sig)}")
    for r in sorted(fig, key=lambda r: (r['kind'], -r['n_ab'])):
        print(f"  {r['kind']:15s} {r['a'][:32]:32s} + {r['b'][:32]:32s} n={r['n_ab']:3d} lift={r['lift']:5.2f} q={r['q']:.2g}")
    print(f"wrote {CSV_OUT.relative_to(REPO_ROOT)} and appended N1 to {MD_OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

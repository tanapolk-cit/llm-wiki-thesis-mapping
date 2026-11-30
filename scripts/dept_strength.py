"""N3 (paper revision, Reviewer 2: "Strength score. It grows with department size and should therefore be normalised").

Strength S_i = sum_j J(i, j) over all other theses (scoring.connectedness; Jaccard of the pooled label sets). Split it
into the part from the thesis's own department and the part from other departments:
  S_in  = sum of J over same-department theses,   mean_in  = S_in  / (n_d - 1)
  S_out = sum of J over other-department theses,  mean_out = S_out / (N - n_d)
mean_in and mean_out are averages, so they do not grow with department size. Reports, per department, the medians of
S, S_in, S_out, mean_in, mean_out, the periphery (bottom decile of the corpus) under S and under the normalised score
mean_all = (mean_in + mean_out) / 2 (equal weight to own and other departments), and the rank correlation between
department size and median score.

Appends section N3 to paper/revision/numbers_revision.md and writes ops/scores/dept_strength.csv.
Read-only over the labels; ASCII-only stdout.  Usage: python ops/scripts/dept_strength.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402
from paper_figures_v2 import dshort  # noqa: E402

GRAPH = REPO_ROOT / "data" / "label_graph.json"
CONN = OUT / "connectedness.csv"
CSV_OUT = OUT / "dept_strength.csv"
MD_OUT = OUT / "numbers_revision.md"


def labels_of(r: dict) -> set:  # identical to scoring.connectedness
    return {f"{ns}:{x}" for dim, ns in (("methods", "m"), ("topics", "t"), ("triz", "z")) for x in r.get(dim, [])}


def main() -> None:
    g = json.loads(GRAPH.read_text(encoding="utf-8"))
    th = g["theses"]
    cv = g.get("corpus_version")
    dept = {fm["id"]: fm.get("department", "") for _p, fm, _l, _b in iter_theses() if fm and fm.get("id") in th}
    ids = sorted(th)
    N = len(ids)
    L = [labels_of(th[t]) for t in ids]
    D = np.array([dept[t] for t in ids])
    J = np.zeros((N, N))
    for i in range(N):
        for j in range(i + 1, N):
            u = len(L[i] | L[j])
            J[i, j] = J[j, i] = len(L[i] & L[j]) / u if u else 0.0
    cnt = Counter(D)
    order = [d for d, _ in cnt.most_common()]
    same = D[:, None] == D[None, :]
    S = J.sum(1)
    S_in = (J * same).sum(1)
    S_out = S - S_in
    nd = np.array([cnt[d] for d in D])
    m_in = S_in / (nd - 1)
    m_out = S_out / (N - nd)
    m_all = (m_in + m_out) / 2

    conn = {r["id"]: float(r["strength"]) for r in csv.DictReader(
        l for l in CONN.open(encoding="utf-8") if not l.startswith("#"))}
    maxdiff = max(abs(conn[t] - S[i]) for i, t in enumerate(ids))

    k = N // 10
    per_S = set(sorted(range(N), key=lambda i: (S[i], ids[i]))[:k])
    per_n = set(sorted(range(N), key=lambda i: (m_all[i], ids[i]))[:k])

    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# corpus_version", cv, "N", N])
        w.writerow(["id", "dept_n", "S", "S_in", "S_out", "mean_in", "mean_out", "mean_all", "periphery_S", "periphery_norm"])
        for i, t in enumerate(ids):
            w.writerow([t, nd[i], f"{S[i]:.4f}", f"{S_in[i]:.4f}", f"{S_out[i]:.4f}", f"{m_in[i]:.4f}",
                        f"{m_out[i]:.4f}", f"{m_all[i]:.4f}", int(i in per_S), int(i in per_n)])

    rows = []
    for d in order:
        idx = np.where(D == d)[0]
        rows.append((d, cnt[d], np.median(S[idx]), np.median(S_in[idx]), np.median(S_out[idx]), np.median(m_in[idx]),
                     np.median(m_out[idx]), np.median(m_all[idx]), sum(i in per_S for i in idx),
                     sum(i in per_n for i in idx)))
    sizes = [r[1] for r in rows]
    rho = {name: spearmanr(sizes, [r[c] for r in rows]) for name, c in
           (("S", 2), ("S_in", 3), ("S_out", 4), ("mean_in", 5), ("mean_out", 6), ("mean_all", 7))}

    lines = ["", f"## N3 - strength split by department and normalised for size (generated "
             f"{dt.datetime.now().astimezone().isoformat(timespec='seconds')} by ops/scripts/dept_strength.py; "
             f"corpus_version {cv}; N = {N})", "",
             f"S recomputed here matches ops/scores/connectedness.csv (max abs diff {maxdiff:.4f}). "
             f"mean_in = S_in/(n_d-1), mean_out = S_out/(N-n_d), mean_all = (mean_in+mean_out)/2. "
             f"Periphery = bottom {k} theses of the corpus.", "",
             "| department | n | med S | med S_in | med S_out | med mean_in | med mean_out | med mean_all | periph S | periph norm |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {dshort(r[0])} | {r[1]} | {r[2]:.1f} | {r[3]:.1f} | {r[4]:.1f} | {r[5]:.3f} | {r[6]:.3f} | "
                     f"{r[7]:.3f} | {r[8]} | {r[9]} |")
        print(f"  {dshort(r[0]):14s} n={r[1]:3d} S {r[2]:5.1f} S_in {r[3]:5.1f} S_out {r[4]:5.1f} "
              f"m_in {r[5]:.3f} m_out {r[6]:.3f} m_all {r[7]:.3f} periphS {r[8]:2d} periphN {r[9]:2d}")
    lines += ["", "Spearman rho between department size and department median (7 departments):", ""]
    for name, (rv, p) in rho.items():
        lines.append(f"- {name}: rho = {rv:.2f}, p = {p:.3f}")
        print(f"  rho size vs {name:8s} {rv:5.2f} (p {p:.3f})")
    lines.append(f"\nPeriphery overlap between S and normalised score: {len(per_S & per_n)} of {k}")
    with MD_OUT.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"max diff vs connectedness.csv {maxdiff:.4f}; periphery overlap {len(per_S & per_n)}/{k}")
    print(f"wrote {CSV_OUT.relative_to(REPO_ROOT)} and appended N3 to {MD_OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

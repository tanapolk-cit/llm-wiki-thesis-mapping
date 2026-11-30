"""N2 (paper revision, Reviewer 2: "the 62% share of same-department neighbours is partly expected, because many topic
labels effectively correspond to a single department").

Same statistic as paper_tables_v2.fig_label_graph: for each thesis, its k = 5 most similar theses by Jaccard overlap of
the label set (ties broken by id); the share of them in the thesis's own department, averaged over theses. Chance level
= probability that a random other thesis is in the same department ((n_d - 1)/(N - 1) per department; overall the
size-weighted mean). Recomputed for several label sets, so the topic labels' contribution can be seen:
  all = topics + methods + TRIZ (the paper's 62%), no_topics = methods + TRIZ, and each dimension alone.

Appends section N2 to paper/revision/numbers_revision.md. Read-only; ASCII-only stdout.
Usage: python ops/scripts/dept_neighbours.py
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_io import REPO_ROOT, OUT, iter_theses  # noqa: E402
from paper_figures_v2 import dshort  # noqa: E402

K = 5
GRAPH = REPO_ROOT / "data" / "label_graph.json"
MD_OUT = OUT / "numbers_revision.md"
SETS = {"all": ("topics", "methods", "triz"), "no_topics": ("methods", "triz"),
        "topics": ("topics",), "methods": ("methods",), "triz": ("triz",)}
NS = {"topics": "t", "methods": "m", "triz": "z"}


def labels(r: dict, dims) -> set:
    return {f"{NS[d]}:{x}" for d in dims for x in r[d] if x and x != "none"}


def shares(ids, dept, P):
    n = len(ids)
    S = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            a, b = P[ids[i]], P[ids[j]]
            u = len(a | b)
            S[i, j] = S[j, i] = len(a & b) / u if u else 0.0
    same = Counter()
    for i, t in enumerate(ids):
        nb = sorted((j for j in range(n) if j != i), key=lambda j: (-S[i, j], ids[j]))[:K]
        same[dept[t]] += sum(dept[ids[j]] == dept[t] for j in nb) / K
    return same


def main() -> None:
    g = json.loads(GRAPH.read_text(encoding="utf-8"))
    th = g["theses"]
    dept = {fm["id"]: fm.get("department", "") for _p, fm, _l, _b in iter_theses() if fm and fm.get("id") in th}
    ids = sorted(th)
    N = len(ids)
    cnt = Counter(dept[t] for t in ids)
    order = [d for d, _ in cnt.most_common()]
    chance_all = sum(c / N * (c - 1) / (N - 1) for c in cnt.values())
    res = {}
    for name, dims in SETS.items():
        P = {t: labels(th[t], dims) for t in ids}
        res[name] = shares(ids, dept, P)
        print(f"{name:10s} overall {sum(res[name].values()) / N:.3f} (chance {chance_all:.3f})")

    lines = ["", f"## N2 - same-department share of the {K} nearest neighbours (generated "
             f"{dt.datetime.now().astimezone().isoformat(timespec='seconds')} by ops/scripts/dept_neighbours.py; "
             f"corpus_version {g.get('corpus_version')}; N = {N})", "",
             "Label sets: all = topics + methods + TRIZ (paper Fig. 2 text); no_topics = methods + TRIZ.", "",
             "| label set | overall share | chance | ratio |", "|---|---:|---:|---:|"]
    for name in SETS:
        o = sum(res[name].values()) / N
        lines.append(f"| {name} | {o:.3f} | {chance_all:.3f} | {o / chance_all:.2f} |")
    lines += ["", "| department | n | chance | all | ratio all | no_topics | ratio no_topics |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for d in order:
        ch = (cnt[d] - 1) / (N - 1)
        a, b = res["all"][d] / cnt[d], res["no_topics"][d] / cnt[d]
        lines.append(f"| {dshort(d)} | {cnt[d]} | {ch:.3f} | {a:.3f} | {a / ch:.1f} | {b:.3f} | {b / ch:.1f} |")
        print(f"  {dshort(d):14s} n={cnt[d]:3d} chance {ch:.3f} all {a:.3f} ({a / ch:4.1f}x) "
              f"no_topics {b:.3f} ({b / ch:4.1f}x)")
    with MD_OUT.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"appended N2 to {MD_OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

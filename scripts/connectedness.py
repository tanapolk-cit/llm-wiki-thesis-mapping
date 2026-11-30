#!/usr/bin/env python3
"""connectedness.py - graph degree per thesis (reported SEPARATELY from novelty).

Connectedness measures how embedded a thesis is in existing patterns: how many label pages
it links to and how many other theses share >=1 label (binary count), plus the weighted strength = sum of the
Jaccard overlaps with those theses (decision E: both are reported). High connectedness is NOT novelty -
a connected thesis may be conventional OR a novel recombiner. Reported alongside, never as, novelty.

Reads ops/label_graph.json; emits ops/scores/connectedness.csv.

Usage: python ops/scripts/connectedness.py
"""
from __future__ import annotations
import csv
from pathlib import Path

from data_io import OUT
from scoring_core import load_graph, connectedness


def main() -> int:
    graph = load_graph()
    theses = graph["theses"]
    cv = graph.get("corpus_version")
    degrees, mean_ld = connectedness(theses)

    outdir = OUT
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "connectedness.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        f.write(f"# corpus_version={cv} mean_label_degree={mean_ld}\n")
        wr = csv.writer(f)
        wr.writerow(["id", "label_degree", "co_label_neighbours", "label_degree_vs_mean", "strength", "strength_mean"])
        for i in theses:
            d = degrees[i]
            wr.writerow([i, d["label_degree"], d["co_label_neighbours"], d["label_degree_vs_mean"], d["strength"],
                         d["strength_mean"]])
    print(f"Wrote {path.name} for {len(theses)} theses (mean label degree={mean_ld})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Released copy of ops/scripts/scoring.py (load_graph, jaccard, similarity, connectedness) (vault). Logic unchanged; see scripts/PORTING.md for the edits."""
from __future__ import annotations

from data_io import load_graph  # noqa: F401  (released path)

DIMS = ("methods", "topics", "triz")  # order matches similarity weight keys


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 0.0
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def similarity(rec_i: dict, rec_j: dict, w: dict) -> float:
    """Weighted mean of per-dimension Jaccard overlap. w keys: methods/topics/triz."""
    total = 0.0
    for dim in DIMS:
        wt = w.get(dim, 0.0)
        total += wt * jaccard(set(rec_i.get(dim, [])), set(rec_j.get(dim, [])))
    return total  # weights sum ~1 -> already 0..1


def connectedness(theses: dict) -> dict:
    """Degree = number of distinct label pages linked + number of co-label thesis neighbours.
    Reported SEPARATELY from novelty (connectedness != novelty)."""
    # co-label neighbours: theses sharing >=1 label
    label_to_theses = {}
    def labels_of(rec):
        out = []
        for dim, ns in (("methods", "m"), ("topics", "t"), ("triz", "z")):
            out += [f"{ns}:{x}" for x in rec.get(dim, [])]
        return set(out)

    thesis_labels = {i: labels_of(r) for i, r in theses.items()}
    for i, labs in thesis_labels.items():
        for lab in labs:
            label_to_theses.setdefault(lab, set()).add(i)

    # strength (decision E) = sum of relatedness over neighbours, relatedness = Jaccard of the pooled label sets;
    # unlike the binary count it is not inflated by one shared generic label
    degrees = {}
    n = len(thesis_labels)
    for i, labs in thesis_labels.items():
        co = set()
        for lab in labs:
            co |= label_to_theses[lab]
        co.discard(i)
        strength = sum(jaccard(labs, thesis_labels[j]) for j in co)
        degrees[i] = {"label_degree": len(labs), "co_label_neighbours": len(co), "strength": round(strength, 4),
                      "strength_mean": round(strength / (n - 1), 4) if n > 1 else 0.0}

    mean_ld = (sum(d["label_degree"] for d in degrees.values()) / len(degrees)) if degrees else 0.0
    for i, d in degrees.items():
        d["label_degree_vs_mean"] = round(d["label_degree"] / mean_ld, 3) if mean_ld else 0.0
    return degrees, round(mean_ld, 3)

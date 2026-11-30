"""Released copy of ops/scripts/relabel_checks.py (stats) and cross_model_check.py (compare) (vault). Logic unchanged; see scripts/PORTING.md for the edits."""
from __future__ import annotations

import math
from collections import defaultdict

DIMS = ("topics", "methods", "triz")


def _gammaincc(a: float, x: float) -> float:
    """Regularised upper incomplete gamma Q(a, x) (Numerical Recipes series / continued fraction)."""
    if x <= 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - gln)
    b, c, d = x + 1 - a, 1e300, 1.0 / (x + 1 - a)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        h *= d * c
        if abs(d * c - 1) < 1e-12:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_sf(x: float, df: int) -> float:
    return _gammaincc(df / 2.0, x / 2.0) if df > 0 else float("nan")


def chi2_table(table: dict[tuple[str, str], int]) -> tuple[float, int, float]:
    """-> (chi2, df, min expected) for a label x batch count table (rows/cols with zero total dropped)."""
    rows, cols = defaultdict(int), defaultdict(int)
    for (r, c), n in table.items():
        rows[r] += n
        cols[c] += n
    tot = sum(rows.values())
    rows = {k: v for k, v in rows.items() if v}
    cols = {k: v for k, v in cols.items() if v}
    if tot == 0 or len(rows) < 2 or len(cols) < 2:
        return 0.0, 0, float("nan")
    x, emin = 0.0, float("inf")
    for r, rn in rows.items():
        for c, cn in cols.items():
            e = rn * cn / tot
            emin = min(emin, e)
            x += (table.get((r, c), 0) - e) ** 2 / e
    return x, (len(rows) - 1) * (len(cols) - 1), emin


def kappa(pairs: list[tuple[int, int]]) -> float:
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 1.0


def compare(a: dict, b: dict) -> tuple[int, dict]:
    both = sorted(set(a) & set(b))
    res = {}
    for dim in DIMS:
        vocab = sorted({lab for t in both for lab in a[t][dim] | b[t][dim]})
        pairs = [(int(lab in a[t][dim]), int(lab in b[t][dim])) for t in both for lab in vocab]
        n = len(both) or 1
        res[dim] = (kappa(pairs), sum(a[t][dim] == b[t][dim] for t in both) / n,
                    sum(jaccard(a[t][dim], b[t][dim]) for t in both) / n)
    return len(both), res

#!/usr/bin/env python3
"""relabel_checks.py - step-4 consistency checks for the relabelling (spec/QA-L1L2.md §2.1, QA2 §3).

  (a) batch effect: per dimension, label x batch chi-square of independence computed WITHIN each department
      and summed over departments (stratified chi-square, df summed). v1 batch = worker batch
      (ops/worklist_full.csv `assignee`, S1..S5); v2 batch = the same number of equal consecutive blocks of the
      seed-fixed worklist order. Sparse tables make the p-value approximate; minimum expected counts are reported.
  (b) stability: p3 vs p4 on the p4 sample - pooled Cohen's kappa over (thesis x label) presence, per dimension
      (TRIZ "none" counts as its own label), plus exact-set agreement and mean Jaccard.
  (c) v1 vs v2: distinct labels, largest label share, labels per thesis; TRIZ (same vocabulary) kappa + Jaccard.
Writes <base>/checks_report.md. --pilot runs (c) only. ASCII-only stdout.

Usage: python ops/scripts/relabel_checks.py [--pilot]
"""
from __future__ import annotations
import argparse
import json
import math
from collections import Counter, defaultdict

from common import REPO_ROOT
from relabel_common import base_dir, now, out_dir, read_rows

DIMS = ("topics", "methods", "triz")


# ------------------------------------------------------------------ stats (stdlib)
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


# ------------------------------------------------------------------ data
def load_p3(phase: str, pilot: bool) -> dict[str, dict[str, set]]:
    base, od = base_dir(pilot), out_dir(phase, pilot)
    out = {}
    for r in read_rows(base / f"status_{phase}.csv"):
        if r["status"] not in ("valid", "valid_warn"):
            continue
        d = json.loads((od / f"{r['id']}.json").read_text(encoding="utf-8"))
        out[r["id"]] = {"topics": {x["label"] for x in d["topics"]}, "methods": {x["label"] for x in d["methods"]},
                        "triz": {"none"} if d["triz"] == "none" else {x["principle"] for x in d["triz"]}}
    return out


def load_v1() -> tuple[dict, dict]:
    labels, dept = {}, {}
    for r in read_rows(base_dir(False) / "labels_v1.csv"):
        labels[r["id"]] = {d: {x for x in r[d].split(";") if x} or ({"none"} if d == "triz" else set()) for d in DIMS}
        dept[r["id"]] = r["department"]
    return labels, dept


def stratified(labels: dict, batch: dict, dept: dict, dim: str) -> tuple[float, int, float, float]:
    by_dept = defaultdict(lambda: defaultdict(int))
    for tid, ls in labels.items():
        if tid in batch:
            for lab in ls[dim]:
                by_dept[dept.get(tid, "")][(lab, batch[tid])] += 1
    x, df, emin = 0.0, 0, float("inf")
    for t in by_dept.values():
        a, b, e = chi2_table(t)
        x, df = x + a, df + b
        if b:
            emin = min(emin, e)
    return x, df, chi2_sf(x, df), emin


def summary(labels: dict, dim: str) -> tuple[int, str, float, float]:
    c = Counter(lab for ls in labels.values() for lab in ls[dim])
    n = len(labels) or 1
    top, k = c.most_common(1)[0] if c else ("-", 0)
    return len(c), top, k / n, sum(len(ls[dim]) for ls in labels.values()) / n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    base = base_dir(a.pilot)
    v1, dept = load_v1()
    v2 = load_p3("p3", a.pilot)
    out = ["# Relabelling consistency checks", "", f"Generated {now()} by relabel_checks.py; pilot={a.pilot}; "
           f"v2 theses with valid p3: {len(v2)}.", ""]

    if not a.pilot:
        v1_batch = {r["id"]: r["assignee"] for r in read_rows(REPO_ROOT / "ops" / "worklist_full.csv")}
        n_b = len(set(v1_batch.values())) or 1
        order = [r["id"] for r in read_rows(base / "worklist.csv")]
        size = math.ceil(len(order) / n_b)
        v2_batch = {t: f"B{i // size + 1}" for i, t in enumerate(order)}
        out += ["## (a) Batch effect - stratified chi-square within department", "",
                f"v1 batches: worker batches ({n_b}); v2 batches: {n_b} consecutive blocks of the worklist.", "",
                "| dimension | version | chi2 | df | p | min expected |", "|---|---|---:|---:|---:|---:|"]
        for dim in DIMS:
            for name, labs, bt in (("v1", v1, v1_batch), ("v2", v2, v2_batch)):
                x, df, p, e = stratified({t: l for t, l in labs.items() if t in v2}, bt, dept, dim)
                out.append(f"| {dim} | {name} | {x:.1f} | {df} | {p:.4f} | {e:.2f} |")
                print(f"(a) {dim:7s} {name}: chi2={x:.1f} df={df} p={p:.4f}")
        p4 = load_p3("p4", False)
        both = sorted(set(p4) & set(v2))
        out += ["", "## (b) Stability - p3 vs p4 re-run", "", f"Theses with both outputs: {len(both)}.", "",
                "| dimension | pooled kappa | exact-set agreement | mean Jaccard |", "|---|---:|---:|---:|"]
        for dim in DIMS:
            vocab = sorted({lab for t in both for lab in v2[t][dim] | p4[t][dim]})
            pairs = [(int(lab in v2[t][dim]), int(lab in p4[t][dim])) for t in both for lab in vocab]
            ex = sum(v2[t][dim] == p4[t][dim] for t in both) / (len(both) or 1)
            mj = sum(jaccard(v2[t][dim], p4[t][dim]) for t in both) / (len(both) or 1)
            out.append(f"| {dim} | {kappa(pairs):.3f} | {ex:.1%} | {mj:.3f} |")
            print(f"(b) {dim:7s}: kappa={kappa(pairs):.3f} exact={ex:.1%} jaccard={mj:.3f} (n={len(both)})")

    out += ["", "## (c) v1 vs v2", "", "| dimension | version | distinct labels | largest label | share | labels/thesis |",
            "|---|---|---:|---|---:|---:|"]
    sub_v1 = {t: v1[t] for t in v2 if t in v1}
    for dim in DIMS:
        for name, labs in (("v1", sub_v1), ("v2", v2)):
            n, top, sh, per = summary(labs, dim)
            out.append(f"| {dim} | {name} | {n} | {top} | {sh:.1%} | {per:.2f} |")
            print(f"(c) {dim:7s} {name}: distinct={n} top={top} share={sh:.1%} per_thesis={per:.2f}")
    ids = sorted(sub_v1)
    vocab = sorted({z for t in ids for z in v1[t]["triz"] | v2[t]["triz"]})
    pairs = [(int(z in v1[t]["triz"]), int(z in v2[t]["triz"])) for t in ids for z in vocab]
    mj = sum(jaccard(v1[t]["triz"], v2[t]["triz"]) for t in ids) / (len(ids) or 1)
    out += ["", f"TRIZ v1 vs v2 (same 40-principle vocabulary): pooled kappa {kappa(pairs):.3f}, mean Jaccard {mj:.3f}."]
    print(f"(c) triz v1 vs v2: kappa={kappa(pairs):.3f} jaccard={mj:.3f}")
    (base / "checks_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {base.name}/checks_report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

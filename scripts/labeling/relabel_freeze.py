#!/usr/bin/env python3
"""relabel_freeze.py - snapshot the current (v1) Layer 2 labels before relabelling.

Writes ops/relabel/labels_v1.csv: id, department, academic_year_be, topics, methods, triz
(multi-valued fields joined with ';'). Refuses to overwrite an existing snapshot unless --force,
so v1 stays the pre-relabel state even if this is re-run after a merge.

Usage: python ops/scripts/relabel_freeze.py [--force]
"""
from __future__ import annotations
import argparse

from common import iter_theses
from relabel_common import RELABEL_DIR, load_manifest, now, save_manifest, sha256_file, write_rows

FIELDS = ["id", "department", "academic_year_be", "topics", "methods", "triz"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out = RELABEL_DIR / "labels_v1.csv"
    if out.exists() and not a.force:
        print(f"exists, not overwritten: {out.relative_to(RELABEL_DIR.parents[1])} (use --force)")
        return 0
    rows = []
    for _, fm, _, _ in iter_theses():
        rows.append({
            "id": fm.get("id"), "department": fm.get("department") or "",
            "academic_year_be": fm.get("academic_year_be") or "",
            "topics": ";".join(map(str, fm.get("topics") or [])),
            "methods": ";".join(map(str, fm.get("methods") or [])),
            "triz": ";".join(map(str, fm.get("triz") or [])),
        })
    rows.sort(key=lambda r: str(r["id"]))
    write_rows(out, FIELDS, rows)
    m = load_manifest()
    m["labels_v1"] = {"file": "ops/relabel/labels_v1.csv", "n": len(rows), "frozen_at": now(), "sha256": sha256_file(out)}
    save_manifest(m)
    n_lab = {d: len({x for r in rows for x in r[d].split(";") if x}) for d in ("topics", "methods", "triz")}
    print(f"froze {len(rows)} theses -> ops/relabel/labels_v1.csv; distinct v1 labels {n_lab}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

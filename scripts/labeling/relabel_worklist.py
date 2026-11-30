#!/usr/bin/env python3
"""relabel_worklist.py - seed-fixed processing order for the relabelling.

In scope = every thesis note in wiki/theses (by frontmatter id) that has raw/sections/<id>.md.
Writes (all under ops/relabel/):
  worklist.csv     order, id, department, academic_year_be, excerpt_chars   (seed relabel.seed_worklist)
  pilot_list.csv   the first relabel.pilot_n rows of the worklist
  p4_sample.csv    order, id, ...  - relabel.p4_n theses drawn and ordered with relabel.seed_p4
Records seeds + counts in run_manifest.json. Deterministic: same notes + seeds -> same files.

Usage: python ops/scripts/relabel_worklist.py
"""
from __future__ import annotations
import random
from collections import Counter

from common import iter_theses
from relabel_common import (RELABEL_DIR, SECTIONS_DIR, load_manifest, now, relabel_cfg, save_manifest,
                            sha256_file, write_rows)

FIELDS = ["order", "id", "department", "academic_year_be", "excerpt_chars"]


def main() -> int:
    cfg = relabel_cfg()
    meta, missing = {}, []
    for _, fm, _, _ in iter_theses():
        tid = str(fm.get("id") or "")
        ex = SECTIONS_DIR / f"{tid}.md"
        if not ex.exists():
            missing.append(tid)
            continue
        meta[tid] = {"id": tid, "department": fm.get("department") or "",
                     "academic_year_be": fm.get("academic_year_be") or "",
                     "excerpt_chars": len(ex.read_text(encoding="utf-8"))}
    ids = sorted(meta)  # sorted first so the shuffle does not depend on directory order
    order = ids[:]
    random.Random(cfg["seed_worklist"]).shuffle(order)
    rows = [{"order": i + 1, **meta[t]} for i, t in enumerate(order)]
    write_rows(RELABEL_DIR / "worklist.csv", FIELDS, rows)
    write_rows(RELABEL_DIR / "pilot_list.csv", FIELDS, rows[:cfg["pilot_n"]])

    rng = random.Random(cfg["seed_p4"])
    p4 = rng.sample(ids, cfg["p4_n"])  # sample() already returns a random order
    write_rows(RELABEL_DIR / "p4_sample.csv", FIELDS, [{"order": i + 1, **meta[t]} for i, t in enumerate(p4)])

    m = load_manifest()
    m["worklist"] = {
        "built_at": now(), "seed_worklist": cfg["seed_worklist"], "seed_p4": cfg["seed_p4"],
        "n_in_scope": len(ids), "n_missing_excerpt": len(missing), "pilot_n": cfg["pilot_n"], "p4_n": cfg["p4_n"],
        "sha256": {f: sha256_file(RELABEL_DIR / f) for f in ("worklist.csv", "pilot_list.csv", "p4_sample.csv")},
    }
    save_manifest(m)

    pilot_depts = Counter(r["department"] for r in rows[:cfg["pilot_n"]])
    print(f"in scope {len(ids)}, missing excerpt {len(missing)} {missing[:5]}")
    print(f"pilot: {[r['id'] for r in rows[:cfg['pilot_n']]]}")
    print(f"pilot departments: {dict(pilot_depts)}")
    print(f"p4 sample: {len(p4)} (first {p4[:3]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

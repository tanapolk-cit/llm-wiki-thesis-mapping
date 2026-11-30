#!/usr/bin/env python3
"""repair_excerpts.py - one-off repair of the Layer 2 inputs (2026-10-30; decision recorded in wiki/log.md).

Found while annotating the validation sample:
  1. id collisions: 1332_* and 1333_* (and 141_*, out of scope) are TWO theses each; extraction keyed on the numeric
     prefix, so one PDF's text overwrote the other's. Fix: filename order, first keeps the id, the next gets 'b'
     (same rule as triage_pdfs.py now); re-extract the four in-scope PDFs.
  2. legacy Thai font encodings (PUA tone marks, Latin-1 stand-ins, control bytes) -> common.normalise_thai.
  3. chapter detection failed on those encodings -> extract_sections.CH now tolerates them.
Steps (default = dry run, writes only the report):
  - candidates = collision ids + in-scope theses whose text needed a repair other than sara am, or whose excerpt
    was a fallback slice;
  - rebuild each candidate's excerpt; it counts as CHANGED only if it differs from normalise_thai(old excerpt), so a
    pure sara-am difference keeps the old file byte-identical (what p3 saw stays what p3 saw);
  - report -> ops/relabel/repair_2026-10-30.csv (id, reasons, old/new fallback, changed).
--apply: backs up to _archive/pre-repair-2026-10-30/, fixes the manifest ids, re-extracts the collided PDFs,
         writes the CHANGED excerpts, moves their p3 (and p4) outputs to ops/relabel/superseded/pre-repair-<date>/,
         adds t1332b/t1333b to worklist.csv and lists the changed ids in repair_rerun_ids.csv. The runner then
         re-does exactly those (it skips valid outputs):
         python ops/scripts/relabel_codex_run.py --phase p3   (then --phase p4)
ASCII-only stdout.

Usage: python ops/scripts/repair_excerpts.py [--apply]
"""
from __future__ import annotations
import argparse
import csv
import shutil
from pathlib import Path

from common import REPO_ROOT, load_config, normalise_thai
import extract_sections as es
from extract_text import extract_digital

TAG = "2026-10-30"
MANIFEST = REPO_ROOT / "ops" / "triage_manifest.csv"
RELABEL = REPO_ROOT / "ops" / "relabel"
REPORT = RELABEL / f"repair_{TAG}.csv"
RERUN = RELABEL / "repair_rerun_ids.csv"
BACKUP = REPO_ROOT / "_archive" / f"pre-repair-{TAG}"
FALLBACK = "chapters not fully detected"


def manifest_fixed() -> tuple[list[dict], dict[str, str]]:
    """Manifest rows with collision-free ids; -> (rows, {new_id: filename}) for the renamed/collided rows."""
    rows = list(csv.DictReader(MANIFEST.open(encoding="utf-8")))
    seen, collided = set(), {}
    by_base = {}
    for r in rows:
        by_base.setdefault(r["id"], []).append(r)
    for base, group in by_base.items():
        if len(group) < 2:
            continue
        for k, r in enumerate(sorted(group, key=lambda r: r["filename"])):
            r["id"] = base + ("" if k == 0 else "bcdefgh"[k - 1])
            collided[r["id"]] = r["filename"]
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "ids still collide"
    return rows, collided


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    corpus = REPO_ROOT / load_config()["corpus_dir"]
    rows, collided = manifest_fixed()
    worklist = list(csv.DictReader((RELABEL / "worklist.csv").open(encoding="utf-8")))
    scope = [r["id"] for r in worklist]
    new_ids = [t for t in collided if t not in scope and t.rstrip("bcdefgh") in scope]
    coll_scope = sorted(t for t in collided if t.rstrip("bcdefgh") in scope)

    # texts: collided in-scope ids are re-extracted from their own PDF (into memory for the dry run)
    texts = {}
    for t in coll_scope:
        texts[t] = extract_digital(corpus / collided[t])
    report, changed_new = [], {}
    for t in scope + new_ids:
        raw = texts.get(t)
        if raw is None:
            raw = (es.TXT / f"{t}.txt").read_text(encoding="utf-8", errors="replace")
        _, rep = normalise_thai(raw)
        old = (es.OUT / f"{t}.md").read_text(encoding="utf-8") if (es.OUT / f"{t}.md").exists() else ""
        reasons = [k for k in rep if k != "sara_am"]
        if t in coll_scope:
            reasons.append("collision")
        if FALLBACK in old:
            reasons.append("fallback")
        if not reasons:
            continue
        new, ok = es.build_from_text(t, raw)
        # rewrite only when the excerpt p3 saw was itself defective (a repair in the text outside the excerpt, or
        # sara am alone, shifts the section caps by a few characters but changes nothing that matters)
        old_defects = [k for k in normalise_thai(old)[1] if k != "sara_am"]
        is_changed = bool(old_defects) or "collision" in reasons or FALLBACK in old or not old
        reasons = reasons + [f"in_excerpt:{'+'.join(old_defects)}"] if old_defects else reasons
        report.append({"id": t, "reasons": ";".join(reasons), "old_fallback": FALLBACK in old,
                       "new_fallback": not ok, "changed": is_changed})
        if is_changed:
            changed_new[t] = new
    RELABEL.mkdir(parents=True, exist_ok=True)
    with REPORT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "reasons", "old_fallback", "new_fallback", "changed"])
        w.writeheader()
        w.writerows(report)
    n_fb_old = sum(r["old_fallback"] for r in report)
    n_fb_new = sum(r["new_fallback"] for r in report)
    print(f"candidates {len(report)}; excerpts changed {len(changed_new)}; fallback slices {n_fb_old} -> {n_fb_new}")
    print(f"collisions (in scope): {coll_scope}; new ids: {new_ids}")
    print(f"report -> ops/relabel/{REPORT.name}")
    if not a.apply:
        print("dry run - nothing else written (use --apply)")
        return 0

    if BACKUP.exists():
        print(f"REFUSED: {BACKUP.relative_to(REPO_ROOT)} exists")
        return 2
    for src in ("wiki", "raw/sections", "ops/relabel/out/p3", "ops/scores", "ops/validation"):
        shutil.copytree(REPO_ROOT / src, BACKUP / src)
    for src in ("ops/triage_manifest.csv", "ops/relabel/worklist.csv", "ops/relabel/labels_v2.csv",
                "ops/relabel/status_p3.csv", "ops/label_graph.json"):
        (BACKUP / src).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / src, BACKUP / src)
    for t in coll_scope:
        if (es.TXT / f"{t}.txt").exists():
            (BACKUP / "raw/text").mkdir(parents=True, exist_ok=True)
            shutil.copy2(es.TXT / f"{t}.txt", BACKUP / "raw/text" / f"{t}.txt")
        (es.TXT / f"{t}.txt").write_text(texts[t], encoding="utf-8")
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for t, content in changed_new.items():
        (es.OUT / f"{t}.md").write_text(content, encoding="utf-8")
    p4 = {r["id"] for r in csv.DictReader((RELABEL / "p4_sample.csv").open(encoding="utf-8"))}
    moved = 0
    for ph, ids in (("p3", changed_new), ("p4", [t for t in changed_new if t in p4])):
        dst = RELABEL / "superseded" / f"pre-repair-{TAG}" / ph
        dst.mkdir(parents=True, exist_ok=True)
        for t in ids:
            src = RELABEL / "out" / ph / f"{t}.json"
            if src.exists():
                shutil.move(str(src), str(dst / src.name))
                moved += 1
    dept = {r["id"]: r for r in worklist}
    with (RELABEL / "worklist.csv").open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(worklist[0]))
        for i, t in enumerate(new_ids, len(worklist) + 1):
            base = dept[t.rstrip("bcdefgh")]
            w.writerow({**base, "order": i, "id": t, "excerpt_chars": len(changed_new.get(t, ""))})
    with RERUN.open("w", newline="", encoding="utf-8") as f:
        f.write("id\n" + "".join(f"{t}\n" for t in sorted(changed_new)))
    print(f"applied: backup {BACKUP.relative_to(REPO_ROOT)}; manifest ids fixed; {len(coll_scope)} texts re-extracted; "
          f"{len(changed_new)} excerpts written; {moved} p3/p4 outputs moved to superseded/; worklist +{len(new_ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

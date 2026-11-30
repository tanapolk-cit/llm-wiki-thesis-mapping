#!/usr/bin/env python3
"""relabel_finish.py - the post-p4 steps of the relabelling, as one command per stage (no LLM, no Codex).

  (default) preview : check p3/p4 completeness -> relabel_checks.py -> relabel_merge.py --dry-run, then write
                      ops/relabel/finish_report.md (checks, merge counts, hubs that the merge will prune, notes
                      left on v1 labels, level-1 boilerplate backlog). Writes nothing in wiki/.
  --apply           : back up wiki/ to _archive/pre-merge-<date>/wiki -> relabel_merge.py (frontmatter labels,
                      link lines, hub heads, rebuild_hubs, log) -> bump corpus_version in ops/config.yaml ->
                      build_label_graph, similarity_matrix, combination_novelty, connectedness, sensitivity,
                      finalize_scores -> stamp the new corpus_version in every note (frontmatter + Evaluation
                      heading) -> aggregate_scores, aggregate_mapping, connectedness_report -> wiki_lint.
                      Stops at the first failing step. Appends wiki/log.md.
Level 1 of decision F: template sentences are already absent from the narrative sections, so no text is
deleted; the sections marked `rewrite` in rewrite_targets.csv (too short / abstract recycled) stay as they
are and are reported as the open boilerplate backlog. ASCII-only stdout.

Usage: python ops/scripts/relabel_finish.py [--apply [--tag repair]] [--allow-no-p4]
"""
from __future__ import annotations
import argparse
import re
import shutil
import subprocess
import sys
from collections import Counter
from datetime import date

from common import REPO_ROOT, WIKI_DIR, iter_theses, load_config
from relabel_common import RELABEL_DIR, codebook_dir, now, parse_codebook, read_rows

SCRIPTS = REPO_ROOT / "ops" / "scripts"
CONFIG = REPO_ROOT / "ops" / "config.yaml"
REPORT = RELABEL_DIR / "finish_report.md"
SCORE_STEPS = ["build_label_graph", "similarity_matrix", "combination_novelty", "connectedness", "sensitivity",
               "finalize_scores"]
AFTER_STEPS = ["aggregate_scores", "aggregate_mapping", "connectedness_report", "wiki_lint"]


def run(script: str, *args: str) -> str:
    r = subprocess.run([sys.executable, str(SCRIPTS / f"{script}.py"), *args], cwd=REPO_ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = "\n".join((r.stdout or "").strip().splitlines()[-6:])
    print(f"--- {script} {' '.join(args)} (exit {r.returncode})\n{tail}", flush=True)
    if r.returncode != 0:
        print((r.stderr or "").strip()[-1500:])
        raise SystemExit(f"STOPPED: {script} failed; nothing after it was run")
    return r.stdout or ""


def n_valid(phase: str) -> tuple[int, int]:
    rows = read_rows(RELABEL_DIR / f"status_{phase}.csv") if (RELABEL_DIR / f"status_{phase}.csv").exists() else []
    return sum(r["status"] in ("valid", "valid_warn") for r in rows), len(rows)


def completeness(allow_no_p4: bool) -> tuple[bool, list[str]]:
    v3, n3 = n_valid("p3")
    v4, n4 = n_valid("p4")
    want3 = len(read_rows(RELABEL_DIR / "worklist.csv"))
    want4 = len(read_rows(RELABEL_DIR / "p4_sample.csv"))
    lines = [f"- p3: {v3}/{want3} valid", f"- p4: {v4}/{want4} valid"]
    print(f"p3 valid {v3}/{want3}; p4 valid {v4}/{want4}")
    if v3 < want3:
        raise SystemExit("REFUSED: p3 is not complete")
    p4_ok = v4 >= want4
    if not p4_ok and not allow_no_p4:
        print("NOTE: p4 incomplete - stability check (b) will be partial; finish p4 or pass --allow-no-p4")
    return p4_ok, lines


def hub_changes() -> tuple[list[str], list[str], list[tuple[str, list[str]]]]:
    """-> (v1 hub slugs that disappear, codebook slugs that appear, notes that keep labels outside the codebook)."""
    cb = parse_codebook(codebook_dir(False))
    merged = {r["id"] for r in read_rows(RELABEL_DIR / "status_p3.csv") if r["status"] in ("valid", "valid_warn")}
    still_used, leftovers = set(), []
    for _, fm, _, _ in iter_theses():
        tid = str(fm.get("id") or "")
        if tid in merged and str(fm.get("review_status", "")).lower() != "reviewed":
            continue
        old = [f"topics/{t}" for t in fm.get("topics") or [] if t not in cb["topics"]] + \
              [f"methods/{m}" for m in fm.get("methods") or [] if m not in cb["methods"]]
        still_used |= set(old)
        if old:
            leftovers.append((tid, old))
    current = {f"{d}/{p.stem}" for d in ("topics", "methods") for p in (WIKI_DIR / d).glob("*.md")}
    new = {f"{d}/{s}" for d in ("topics", "methods") for s in cb[d]}
    return sorted(current - new - still_used), sorted(new - current), leftovers


def preview(allow_no_p4: bool) -> int:
    p4_ok, comp = completeness(allow_no_p4)
    checks = run("relabel_checks")
    merge = run("relabel_merge", "--dry-run")
    gone, added, leftovers = hub_changes()
    tg = read_rows(RELABEL_DIR / "rewrite_targets.csv")
    backlog = Counter((r["section"], r["reason"]) for r in tg if r["action"] == "rewrite")
    md = ["# Relabel finish - preview", "", f"Generated {now()} by relabel_finish.py (preview; wiki/ unchanged).", "",
          "## Completeness", *comp, "" if p4_ok else "- **p4 incomplete: check (b) below is partial.**", "",
          "## Checks (full table: ops/relabel/checks_report.md)", "```", checks.strip(), "```", "",
          "## Merge dry run (diffs: ops/relabel/merge_preview/, side by side: ops/relabel/comparison.md)",
          "```", merge.strip(), "```", "",
          f"## Hubs: {len(added)} new codebook hub pages, {len(gone)} v1 hub pages pruned by rebuild_hubs", "",
          "Pruned: " + (", ".join(gone) or "none"), "",
          "## Notes that keep labels outside the codebook (not relabelled)", ""]
    md += [f"- {t}: {', '.join(o)}" for t, o in leftovers] or ["- none"]
    md += ["", "These notes have no excerpt, so p1/p3 could not run on them; their v1 hubs stay alive until they get "
           "codebook labels (decide before --apply).", "",
           "## Boilerplate backlog (decision F level 1: no p3r)", "",
           f"{sum(backlog.values())} sections in {len({r['id'] for r in tg if r['action'] == 'rewrite'})} notes stay "
           "as they are (no template sentences left to delete):", "", "| section | reason | sections |", "|---|---|---:|"]
    md += [f"| {s} | {r} | {n} |" for (s, r), n in sorted(backlog.items())]
    md += ["", "## Next", "", "`python ops/scripts/relabel_finish.py --apply` (backs up wiki/ first)."]
    REPORT.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"hubs: +{len(added)} new, -{len(gone)} pruned; notes outside codebook {len(leftovers)}; "
          f"backlog sections {sum(backlog.values())}")
    print("wrote ops/relabel/finish_report.md")
    return 0


def bump_corpus_version() -> tuple[int, int]:
    txt = CONFIG.read_text(encoding="utf-8")
    m = re.search(r"^corpus_version:\s*(\d+)", txt, re.M)
    old = int(m.group(1))
    CONFIG.write_text(txt[:m.start(1)] + str(old + 1) + txt[m.end(1):], encoding="utf-8")
    return old, old + 1


def stamp_notes(cv: int) -> int:
    n = 0
    for path, _, _, _ in iter_theses():
        old = path.read_text(encoding="utf-8")
        new = re.sub(r"^corpus_version: \d+$", f"corpus_version: {cv}", old, count=1, flags=re.M)
        new = re.sub(r"^(## Evaluation\s+\(corpus_version )\d+", rf"\g<1>{cv}", new, count=1, flags=re.M)
        if new != old:
            path.write_text(new, encoding="utf-8")
            n += 1
    return n


def apply(allow_no_p4: bool, tag: str = "") -> int:
    p4_ok, _ = completeness(allow_no_p4)
    if not p4_ok and not allow_no_p4:
        raise SystemExit("REFUSED: p4 incomplete (pass --allow-no-p4 to merge anyway)")
    if not REPORT.exists():
        raise SystemExit("REFUSED: run the preview first and review ops/relabel/finish_report.md")
    backup = REPO_ROOT / "_archive" / f"pre-merge-{date.today().isoformat()}{'-' + tag if tag else ''}" / "wiki"
    if backup.exists():
        raise SystemExit(f"REFUSED: backup {backup.relative_to(REPO_ROOT).as_posix()} already exists")
    shutil.copytree(WIKI_DIR, backup)
    print(f"backup -> {backup.relative_to(REPO_ROOT).as_posix()}")
    run("relabel_merge")
    old, cv = bump_corpus_version()
    print(f"corpus_version {old} -> {cv} in ops/config.yaml")
    for s in SCORE_STEPS:
        run(s)
    print(f"stamped corpus_version {cv} in {stamp_notes(cv)} notes")
    for s in AFTER_STEPS:
        run(s)
    with (WIKI_DIR / "log.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## {date.today().isoformat()} - Relabel finish: scores re-frozen at corpus_version {cv}\n"
                f"- relabel_finish.py --apply: wiki backed up to {backup.relative_to(REPO_ROOT).as_posix()}; merge "
                f"applied; corpus_version {old} -> {cv}; re-ran {', '.join(SCORE_STEPS)}; stamped notes; re-ran "
                f"{', '.join(AFTER_STEPS)}. Boilerplate: decision F level 1 (no p3r); backlog in "
                f"ops/relabel/finish_report.md.\n")
    print("done; see wiki/review-queue.md and ops/relabel/finish_report.md")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--allow-no-p4", action="store_true")
    ap.add_argument("--tag", default="", help="suffix for a second backup on the same day (e.g. repair)")
    a = ap.parse_args()
    load_config()  # fail early on a broken config
    return apply(a.allow_no_p4, a.tag) if a.apply else preview(a.allow_no_p4)


if __name__ == "__main__":
    raise SystemExit(main())

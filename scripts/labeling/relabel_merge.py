#!/usr/bin/env python3
"""relabel_merge.py - apply validated relabelling outputs to the wiki (the ONLY relabel step that edits notes).

  --dry-run : write nothing in wiki/; produce <base>/merge_preview/<id>.diff, <base>/merge_preview/hubs/*.md
              and <base>/comparison.md (v1 vs v2 side by side). --pilot always implies --dry-run.
  (default) : for every id with a valid p3 output (status_p3.csv):
              - frontmatter topics/methods/triz <- p3 labels (TRIZ "none" -> []);
              - the "- Topic: / - Method: / - TRIZ:" link lines <- new links (display names from the codebook);
              - narrative sections <- p3r text where p3r is valid; `delete_only` rows of rewrite_targets.csv get
                the deterministic template-sentence deletion;
              then writes hub heads (definition, criteria, absorbed raw labels) for every codebook label,
              runs rebuild_hubs.py and appends wiki/log.md.
Always writes <base>/labels_v2.csv (id, dimension, label, rationale, design_decision, evidence) and skips notes
with review_status: reviewed. ASCII-only stdout.

Usage: python ops/scripts/relabel_merge.py [--dry-run] [--pilot]
"""
from __future__ import annotations
import argparse
import difflib
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date

from common import REPO_ROOT, WIKI_DIR, iter_theses
from rebuild_hubs import TRIZ
from relabel_boilerplate import clean_section
from relabel_common import (base_dir, codebook_dir, codebook_sha256, now, out_dir, parse_codebook, read_rows,
                            section_spans, write_rows)

V2_FIELDS = ["id", "dimension", "label", "rationale", "design_decision", "evidence"]


def valid_ids(base, phase: str) -> set[str]:
    return {r["id"] for r in read_rows(base / f"status_{phase}.csv") if r["status"] in ("valid", "valid_warn")}


def fm_list(key: str, vals: list[str], quote: bool) -> str:
    inner = ", ".join(json.dumps(v) if quote else v for v in vals)
    return f"{key}: [{inner}]"


def link_lines(p3: dict, cb: dict) -> dict[str, str]:
    t = ", ".join(f"[[{x['label']}|{cb['topics'][x['label']].get('label', x['label'])}]]" for x in p3["topics"])
    m = ", ".join(f"[[{x['label']}|{cb['methods'][x['label']].get('label', x['label'])}]]" for x in p3["methods"])
    if p3["triz"] == "none":
        z = "none"
    else:
        z = ", ".join(f"[[{TRIZ[x['principle']][0]}|{TRIZ[x['principle']][1]}]]" for x in p3["triz"])
    return {"Topic": t, "Method": m, "TRIZ": z}


def new_note_text(text: str, p3: dict, cb: dict, p3r: dict | None, delete_only: set[str]) -> str:
    end = text.find("\n---", 3)
    fm, body = text[:end], text[end:]
    triz = [] if p3["triz"] == "none" else [x["principle"] for x in p3["triz"]]
    for key, vals, quote in (("topics", [x["label"] for x in p3["topics"]], False),
                             ("methods", [x["label"] for x in p3["methods"]], False), ("triz", triz, True)):
        fm, n = re.subn(rf"^{key}: .*$", fm_list(key, vals, quote), fm, count=1, flags=re.M)
        if n != 1:
            raise ValueError(f"frontmatter key {key} not found")
    # narrative sections (replace from the end so earlier offsets stay valid)
    spans = section_spans(body)
    for key, (_, a, b) in sorted(spans.items(), key=lambda kv: -kv[1][1]):
        old = body[a:b]
        if p3r and key in p3r:
            new = p3r[key].strip()
        elif key in delete_only:
            new = clean_section(old)
        else:
            continue
        body = body[:a] + new + "\n\n" + body[b:].lstrip("\n")
    for label, links in link_lines(p3, cb).items():
        body = re.sub(rf"^- {label}: .*$", lambda _m: f"- {label}: {links}", body, count=1, flags=re.M)
    return fm + body


def hub_head(dim: str, slug: str, f: dict, absorbed: list[tuple[str, int]]) -> str:
    lines = [f"# {f.get('label', slug)}", "", f"Definition: {f.get('definition', '')}", "",
             f"- Include: {f.get('include', '')}", f"- Exclude: {f.get('exclude', '')}", "",
             "## Absorbed raw labels", "Open-coding phrases (relabelling phase p1) merged into this label, with thesis counts:"]
    lines += [f"- {ph} ({n})" for ph, n in absorbed] or ["- (none)"]
    return "\n".join(lines) + "\n"


def cell(xs) -> str:
    return "<br>".join(xs) if xs else "-"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    dry = a.dry_run or a.pilot
    base, cbd = base_dir(a.pilot), codebook_dir(a.pilot)
    cb = parse_codebook(cbd)
    lock = cbd / "LOCKED"
    if not lock.exists() or lock.read_text(encoding="utf-8").split()[0] != codebook_sha256(cbd):
        print("REFUSED: codebook not locked or changed since locking")
        return 2
    ok3, ok3r = valid_ids(base, "p3"), valid_ids(base, "p3r")
    targets = read_rows(base / "rewrite_targets.csv")
    rewrite_wanted = {r["id"] for r in targets if r["action"] == "rewrite"}
    delete_only = defaultdict(set)
    for r in targets:
        if r["action"] == "delete_only":
            delete_only[r["id"]].add(r["section"])
    v1 = {r["id"]: r for r in read_rows(base_dir(False) / "labels_v1.csv")}

    prev = base / "merge_preview"
    if dry:
        prev.mkdir(parents=True, exist_ok=True)
    v2_rows, comp, changed, skipped, no_p3r = [], [], 0, 0, []
    for path, fm, _, _ in iter_theses():
        tid = str(fm.get("id") or "")
        if tid not in ok3:
            continue
        if str(fm.get("review_status", "")).lower() == "reviewed":
            skipped += 1
            continue
        p3 = json.loads((out_dir("p3", a.pilot) / f"{tid}.json").read_text(encoding="utf-8"))
        p3r = None
        if tid in ok3r:
            p3r = json.loads((out_dir("p3r", a.pilot) / f"{tid}.json").read_text(encoding="utf-8"))["sections"]
        elif tid in rewrite_wanted:
            no_p3r.append(tid)
        for dim in ("topics", "methods"):
            for x in p3[dim]:
                v2_rows.append({"id": tid, "dimension": dim, "label": x["label"], "rationale": x["rationale"],
                                "design_decision": "", "evidence": x["evidence"]})
        if p3["triz"] == "none":
            v2_rows.append({"id": tid, "dimension": "triz", "label": "none", "rationale": p3["triz_none_reason"],
                            "design_decision": "", "evidence": ""})
        else:
            for x in p3["triz"]:
                v2_rows.append({"id": tid, "dimension": "triz", "label": x["principle"], "rationale": x["rationale"],
                                "design_decision": x["design_decision"], "evidence": x["evidence"]})
        old = path.read_text(encoding="utf-8")
        new = new_note_text(old, p3, cb, p3r, delete_only.get(tid, set()))
        if new != old:
            changed += 1
            if dry:
                diff = difflib.unified_diff(old.splitlines(), new.splitlines(), "before", "after", lineterm="", n=1)
                (prev / f"{tid}.diff").write_text("\n".join(diff) + "\n", encoding="utf-8")
            else:
                path.write_text(new, encoding="utf-8")
        o = v1.get(tid, {})
        tz = ["none: " + p3["triz_none_reason"]] if p3["triz"] == "none" else \
             [f"{x['principle']} {TRIZ[x['principle']][1].split(' ', 1)[1]}" for x in p3["triz"]]
        comp.append([tid, str(fm.get("title_en") or ""), fm.get("department") or "",
                     cell(o.get("topics", "").split(";")), cell([x["label"] for x in p3["topics"]]),
                     cell(o.get("methods", "").split(";")), cell([x["label"] for x in p3["methods"]]),
                     cell([f"{z} {TRIZ[z][1].split(' ', 1)[1]}" for z in o.get("triz", "").split(";") if z in TRIZ]),
                     cell(tz), cell(sorted(p3r)) if p3r else "-"])
    write_rows(base / "labels_v2.csv", V2_FIELDS, v2_rows)

    # hub heads from the codebook + absorbed raw labels (raw_pool counts)
    absorbed = defaultdict(list)
    pool = {(r["dimension"], r["phrase"]): int(r["n_theses"]) for r in read_rows(base / "raw_pool.csv")}
    for r in read_rows(cbd / "raw_to_canonical.csv"):
        absorbed[(r["dimension"], r["canonical"])].append((r["phrase"], pool.get((r["dimension"], r["phrase"]), 0)))
    hub_dir = (prev / "hubs") if dry else None
    for dim, folder in (("topics", "topics"), ("methods", "methods")):
        for slug, f in cb[dim].items():
            head = hub_head(dim, slug, f, sorted(absorbed[(dim, slug)], key=lambda x: (-x[1], x[0])))
            if dry:
                hub_dir.mkdir(parents=True, exist_ok=True)
                (hub_dir / f"{folder}__{slug}.md").write_text(head, encoding="utf-8")
            else:
                (WIKI_DIR / folder / f"{slug}.md").write_text(head, encoding="utf-8")

    hdr = ["id", "title_en", "department", "v1 topics", "v2 topics", "v1 methods", "v2 methods", "v1 TRIZ", "v2 TRIZ",
           "rewritten sections"]
    md = [f"# Relabel comparison (v1 vs v2){' - PILOT, throwaway codebook' if a.pilot else ''}", "",
          f"Generated {now()} by relabel_merge.py (dry_run={dry}). Codebook sha256 {codebook_sha256(cbd)[:16]}.", "",
          "| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    md += ["| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in comp]
    (base / "comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    if not dry:
        r = subprocess.run([sys.executable, str(REPO_ROOT / "ops" / "scripts" / "rebuild_hubs.py")],
                           capture_output=True, text=True, encoding="utf-8")
        print(r.stdout.strip())
        with (WIKI_DIR / "log.md").open("a", encoding="utf-8") as f:
            f.write(f"\n## {date.today().isoformat()} - Relabel merge (Layer 2 v2)\n"
                    f"- relabel_merge.py applied {len(ok3)} validated p3 outputs ({changed} notes changed, "
                    f"{skipped} reviewed notes skipped) and {len(ok3r)} p3r rewrites; codebook sha256 "
                    f"{codebook_sha256(cbd)[:16]}; rationales in ops/relabel/labels_v2.csv; hubs rebuilt.\n")
    print(f"merge dry_run={dry} pilot={a.pilot}: p3 valid {len(ok3)}, p3r valid {len(ok3r)}, notes changed {changed}, "
          f"reviewed skipped {skipped}, rewrite wanted but no valid p3r {len(no_p3r)} {no_p3r[:5]}")
    print(f"wrote {base.name}/labels_v2.csv, {base.name}/comparison.md" + (f", {base.name}/merge_preview/" if dry else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

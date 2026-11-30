#!/usr/bin/env python3
"""relabel_codebook_check.py - render, check and lock the topic/method codebook (phase p2).

  --render  : out/p2/codebook_draft.json (the p2 subagent's answer; each cluster lists its pool `phrases`)
              -> <codebook>/topics.md, methods.md, raw_to_canonical.csv. Refuses if the codebook is already LOCKED.
  --check   : parse the codebook files (the user may have edited them) and test decision D:
              relabel.codebook_min_labels..max_labels labels per dimension; no label on more than
              relabel.codebook_max_share of the pooled theses; >= relabel.codebook_min_theses theses per label;
              every raw_pool.csv phrase mapped exactly once to an existing slug; fields present.
              Writes <codebook>/codebook_check.md. Exit 1 on any violation (pilot: report only).
  --lock    : --check must pass (pilot: skipped); writes <codebook>/LOCKED (= hash) and records the
              SHA-256 of topics.md + methods.md + raw_to_canonical.csv in run_manifest.json.
Codebook = codebook/ (pilot: ops/relabel/pilot/codebook/). ASCII-only stdout.

Usage: python ops/scripts/relabel_codebook_check.py --render|--check|--lock [--pilot]
"""
from __future__ import annotations
import argparse
import json
from collections import defaultdict

from relabel_common import (SLUG_RE, ascii, base_dir, codebook_dir, codebook_files, codebook_sha256,
                            load_manifest, now, out_dir, parse_codebook, read_rows, relabel_cfg, save_manifest,
                            sha256_file, write_rows)

DIMS = {"topics": "Topic", "methods": "Method"}
FIELDS = ("label", "definition", "include", "exclude", "examples")
PREAMBLE = {
    "topics": "Topic = the problem domain / application area a thesis addresses (what it is for).",
    "methods": "Method = the technique, technology or engineering approach a thesis uses (how it is done).",
}


def render(pilot: bool) -> int:
    cbd = codebook_dir(pilot)
    if (cbd / "LOCKED").exists():
        print("REFUSED: codebook is LOCKED; edit by hand or remove LOCKED with the user's consent")
        return 2
    d = json.loads((out_dir("p2", pilot) / "codebook_draft.json").read_text(encoding="utf-8"))
    cbd.mkdir(parents=True, exist_ok=True)
    for dim, title in DIMS.items():
        lines = [f"# {title} codebook", "", PREAMBLE[dim],
                 "Assign a label only if its definition and include criteria are met and no exclude criterion applies.",
                 "Format (parsed by scripts): one `## <slug>` block per label with the five fields below.", ""]
        for c in d[dim]:
            ex = c.get("examples") or []
            lines += [f"## {c['slug']}", f"- label: {c['label']}", f"- definition: {c['definition']}",
                      f"- include: {c['include']}", f"- exclude: {c['exclude']}",
                      f"- examples: {', '.join(ex) if isinstance(ex, list) else ex}", ""]
        (cbd / f"{dim}.md").write_text("\n".join(lines), encoding="utf-8")
    rows = [{"dimension": dim, "phrase": ph, "canonical": c["slug"]} for dim in DIMS for c in d[dim] for ph in c["phrases"]]
    rows.sort(key=lambda r: (r["dimension"], r["canonical"], r["phrase"]))
    write_rows(cbd / "raw_to_canonical.csv", ["dimension", "phrase", "canonical"], rows)
    print(f"rendered {len(d['topics'])} topics, {len(d['methods'])} methods, {len(rows)} mappings -> {ascii(cbd.name)}/")
    return 0


def check(pilot: bool) -> tuple[int, list[str]]:
    cfg, cbd, base = relabel_cfg(), codebook_dir(pilot), base_dir(pilot)
    cb = parse_codebook(cbd)
    pool = read_rows(base / "raw_pool.csv")
    mapping = read_rows(cbd / "raw_to_canonical.csv")
    n_theses = len({i for r in pool for i in r["ids"].split(";") if i})
    problems, report = [], []
    for dim in DIMS:
        for slug, f in cb[dim].items():
            if not SLUG_RE.match(slug):
                problems.append(f"{dim}: bad slug {ascii(slug)!r}")
            miss = [k for k in FIELDS if not f.get(k)]
            if miss:
                problems.append(f"{dim}/{slug}: missing fields {miss}")
    mapped = defaultdict(list)
    for r in mapping:
        mapped[(r["dimension"], r["phrase"])].append(r["canonical"])
        if r["canonical"] not in cb.get(r["dimension"], {}):
            problems.append(f"mapping: {ascii(r['phrase'])!r} -> unknown {r['dimension']} slug {ascii(r['canonical'])!r}")
    for k, v in mapped.items():
        if len(v) > 1:
            problems.append(f"mapping: {ascii(k[1])!r} mapped {len(v)} times")
    theses = defaultdict(set)
    for r in pool:
        key = (r["dimension"], r["phrase"])
        if key not in mapped:
            problems.append(f"mapping: pool phrase {ascii(r['phrase'])!r} ({r['dimension']}) is unmapped")
            continue
        theses[(r["dimension"], mapped[key][0])].update(i for i in r["ids"].split(";") if i)
    report.append(f"pooled theses: {n_theses}")
    for dim in DIMS:
        n_lab = len(cb[dim])
        if not cfg["codebook_min_labels"] <= n_lab <= cfg["codebook_max_labels"]:
            problems.append(f"{dim}: {n_lab} labels, need {cfg['codebook_min_labels']}-{cfg['codebook_max_labels']}")
        report += ["", f"## {dim} ({n_lab} labels)", "", "| slug | theses | share |", "|---|---:|---:|"]
        for slug in sorted(cb[dim], key=lambda s: (-len(theses[(dim, s)]), s)):
            n = len(theses[(dim, slug)])
            share = n / n_theses if n_theses else 0
            report.append(f"| {slug} | {n} | {share:.1%} |")
            if share > cfg["codebook_max_share"]:
                problems.append(f"{dim}/{slug}: on {share:.0%} of theses (> {cfg['codebook_max_share']:.0%})")
            if n < cfg["codebook_min_theses"]:
                problems.append(f"{dim}/{slug}: only {n} theses (< {cfg['codebook_min_theses']})")
    txt = ["# Codebook check", "", f"Generated {now()} by relabel_codebook_check.py; pilot={pilot}.", "",
           f"Problems: {len(problems)}", ""] + [f"- {ascii(p)}" for p in problems] + [""] + report
    (cbd / "codebook_check.md").write_text("\n".join(txt) + "\n", encoding="utf-8")
    return (1 if problems else 0), problems


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--render", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--lock", action="store_true")
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    if a.render:
        return render(a.pilot)
    rc, problems = check(a.pilot)
    print(f"codebook check pilot={a.pilot}: {len(problems)} problems (see codebook_check.md)")
    for p in problems[:30]:
        print(f"  {ascii(p)}")
    if a.pilot and rc:
        print("  (pilot: count rules are expected to fail on 10 theses; not blocking)")
    if a.check:
        return 0 if a.pilot else rc
    if rc and not a.pilot:
        print("REFUSED: fix the problems above before locking")
        return 1
    cbd = codebook_dir(a.pilot)
    sha = codebook_sha256(cbd)
    (cbd / "LOCKED").write_text(f"{sha}\nlocked_at {now()}\n", encoding="utf-8")
    m = load_manifest()
    m.setdefault("pilot" if a.pilot else "phases", {}).setdefault("p2", {})["codebook"] = {
        "locked_at": now(), "sha256": sha, "files": {p.name: sha256_file(p) for p in codebook_files(cbd)}}
    save_manifest(m)
    print(f"locked codebook sha256 {sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

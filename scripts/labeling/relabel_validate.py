#!/usr/bin/env python3
"""relabel_validate.py - check subagent outputs of one relabelling phase and build the re-run queue.

  --phase p1|p3|p4|p3r  [--pilot]  [--start]  [--no-move]  [--mark-missing ID ...]

Checks per out/<phase>/<id>.json (spec/relabel-plan.md §5, prompts/schema_*.json):
  p1   : id/phase; 1-3 topics, 1-4 methods, each {phrase (English, ASCII), evidence}; no duplicate phrases.
  p3/p4: id/phase; codebook_sha256 = current codebook; core_improvement {text, evidence};
         1-3 topics, 1-4 methods from the codebook, each {label, rationale, evidence};
         triz = 1-3 {principle "1".."40", design_decision, rationale, evidence}  or  "none" + triz_none_reason.
  p3r  : id/phase; `sections` has exactly the sections listed for the id in rewrite_targets.csv; English text,
         >= relabel.rewrite_min_chars, no headings / wikilinks / template phrases.
Every evidence string must occur in raw/sections/<id>.md after whitespace normalisation (also tried with
all whitespace removed); otherwise a fuzzy window match >= relabel.evidence_fuzzy_min passes with a warning.

Invalid outputs are renamed to <id>.invalid<N>.json (kept for audit) with the error in <id>.error.txt;
an id with relabel.max_attempts invalid files is flagged instead of re-queued. --mark-missing records
an attempt for ids whose subagent finished without writing a file. Run ONLY between waves (never while
subagents are still writing).

Writes <base>/status_<phase>.csv, <base>/queue_<phase>.txt (ids still to run, in worklist order),
<base>/flagged_<phase>.csv. --start records the phase start + prompt/schema hashes in run_manifest.json
and refuses (exit 2) if the prompt changed after valid outputs already exist. ASCII-only stdout.
"""
from __future__ import annotations
import argparse
import json
import re
import sys

from relabel_common import (PHASES, Excerpt, ascii, base_dir, codebook_dir, codebook_sha256, evidence_match,
                            load_manifest, now, out_dir, parse_codebook, phase_ids, prompt_hashes, read_rows,
                            relabel_cfg, save_manifest, script_hashes, write_rows)
from wiki_lint import TEMPLATE_PHRASES

THAI_RE = re.compile(r"[฀-๿]")
_P3_KEYS = {"id", "phase", "codebook_sha256", "core_improvement", "topics", "methods", "triz", "triz_none_reason"}
ALLOWED_KEYS = {"p1": {"id", "phase", "topics", "methods", "notes"}, "p3": _P3_KEYS, "p4": _P3_KEYS,
                "p3r": {"id", "phase", "sections", "notes"}}


class Check:
    def __init__(self, tid: str, cfg: dict):
        self.tid, self.cfg = tid, cfg
        self.errors: list[str] = []
        self.warns: list[str] = []
        self.ex = Excerpt(tid)

    def err(self, msg: str):
        self.errors.append(msg)

    def text(self, obj: dict, key: str, where: str, min_len: int = 1) -> str:
        v = obj.get(key)
        if not isinstance(v, str) or len(v.strip()) < min_len:
            self.err(f"{where}.{key} missing/too short")
            return ""
        return v

    def evidence(self, obj: dict, where: str):
        ev = self.text(obj, "evidence", where)
        if not ev:
            return
        n = len(re.sub(r"\s+", " ", ev).strip())
        if n < self.cfg["evidence_min_chars"] or n > self.cfg["evidence_max_chars"]:
            self.err(f"{where}.evidence length {n} outside {self.cfg['evidence_min_chars']}-{self.cfg['evidence_max_chars']}")
            return
        kind, ratio = evidence_match(ev, self.ex, self.cfg["evidence_fuzzy_min"])
        if kind == "fail":
            self.err(f"{where}.evidence not found verbatim in raw/sections/{self.tid}.md (best fuzzy {ratio:.2f})")
        elif kind == "fuzzy":
            self.warns.append(f"{where}.evidence fuzzy match {ratio:.2f}")

    def items(self, data: dict, key: str, lo_hi) -> list:
        v = data.get(key)
        lo, hi = lo_hi
        if not isinstance(v, list) or not (lo <= len(v) <= hi):
            self.err(f"{key}: need a list of {lo}-{hi} items")
            return []
        bad = [i for i, x in enumerate(v) if not isinstance(x, dict)]
        if bad:
            self.err(f"{key}: items {bad} are not objects")
            return []
        return v


def check_p1(c: Check, d: dict):
    for dim, rng in (("topics", c.cfg["p1_topics"]), ("methods", c.cfg["p1_methods"])):
        seen = set()
        for i, it in enumerate(c.items(d, dim, rng)):
            w = f"{dim}[{i}]"
            ph = c.text(it, "phrase", w, 2)
            if ph:
                if not ph.isascii():
                    c.err(f"{w}.phrase must be English (ASCII)")
                if len(ph) > 80 or len(ph.split()) > 8:
                    c.err(f"{w}.phrase longer than 8 words / 80 chars")
                k = ph.strip().lower()
                if k in seen:
                    c.err(f"{w}.phrase duplicated")
                seen.add(k)
            c.evidence(it, w)


def check_p3(c: Check, d: dict, codebook: dict, cb_sha: str):
    if d.get("codebook_sha256") != cb_sha:
        c.err("codebook_sha256 does not match the current codebook")
    ci = d.get("core_improvement")
    if not isinstance(ci, dict):
        c.err("core_improvement missing")
    else:
        c.text(ci, "text", "core_improvement", 10)
        c.evidence(ci, "core_improvement")
    for dim, rng in (("topics", c.cfg["p3_topics"]), ("methods", c.cfg["p3_methods"])):
        seen = set()
        for i, it in enumerate(c.items(d, dim, rng)):
            w = f"{dim}[{i}]"
            lab = it.get("label")
            if lab not in codebook[dim]:
                c.err(f"{w}.label {ascii(lab)!r} not in codebook {dim}")
            if lab in seen:
                c.err(f"{w}.label duplicated")
            seen.add(lab)
            c.text(it, "rationale", w, 10)
            c.evidence(it, w)
    tz = d.get("triz")
    if tz == "none":
        if not isinstance(d.get("triz_none_reason"), str) or len(d["triz_none_reason"].strip()) < 10:
            c.err('triz "none" needs triz_none_reason')
    else:
        lo, hi = c.cfg["p3_triz"]
        seen = set()
        for i, it in enumerate(c.items(d, "triz", (max(1, lo), hi))):
            w = f"triz[{i}]"
            p = it.get("principle")
            if not (isinstance(p, str) and p.isdigit() and 1 <= int(p) <= 40 and str(int(p)) == p):
                c.err(f'{w}.principle must be a string "1".."40"')
            if p in seen:
                c.err(f"{w}.principle duplicated")
            seen.add(p)
            c.text(it, "design_decision", w, 10)
            c.text(it, "rationale", w, 10)
            c.evidence(it, w)
        if d.get("triz_none_reason"):
            c.warns.append("triz_none_reason given although principles were assigned")


def check_p3r(c: Check, d: dict, wanted: set[str]):
    secs = d.get("sections")
    if not isinstance(secs, dict):
        c.err("sections must be an object {section: text}")
        return
    if set(secs) != wanted:
        c.err(f"sections keys {sorted(map(ascii, secs))} != requested {sorted(wanted)}")
    for k, v in secs.items():
        w = f"sections[{ascii(k)}]"
        if not isinstance(v, str):
            c.err(f"{w} is not text")
            continue
        if len(v.strip()) < c.cfg["rewrite_min_chars"]:
            c.err(f"{w} shorter than {c.cfg['rewrite_min_chars']} chars")
        if len(v) > 3000:
            c.err(f"{w} longer than 3000 chars")
        if len(THAI_RE.findall(v)) > 0.05 * max(1, len(v)):
            c.err(f"{w} is not English (Thai share > 5%)")
        if re.search(r"^#+ ", v, re.M) or "[[" in v:
            c.err(f"{w} contains a heading or wikilink")
        if any(t in v for t in TEMPLATE_PHRASES):
            c.err(f"{w} contains a template phrase")


def attempts(od, tid: str) -> int:
    return len(list(od.glob(f"{tid}.invalid*.json")))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=[p for p in PHASES if p != "p2"])
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--start", action="store_true", help="record phase start + prompt hashes in the manifest")
    ap.add_argument("--no-move", action="store_true", help="report only; do not rename invalid outputs")
    ap.add_argument("--mark-missing", nargs="*", default=[], metavar="ID")
    a = ap.parse_args()
    cfg = relabel_cfg()
    ph, base, od = a.phase, base_dir(a.pilot), out_dir(a.phase, a.pilot)
    od.mkdir(parents=True, exist_ok=True)
    ids = phase_ids(ph, a.pilot)
    if not ids:
        print(f"no ids for phase {ph} (pilot={a.pilot}); build the worklist / rewrite targets first")
        return 1

    codebook, cb_sha, wanted = None, "", {}
    if ph in ("p3", "p4"):
        cbd = codebook_dir(a.pilot)
        codebook = parse_codebook(cbd)
        cb_sha = codebook_sha256(cbd)
        if not codebook["topics"] or not codebook["methods"]:
            print(f"codebook missing/empty in {cbd}")
            return 1
        lock = cbd / "LOCKED"
        if not lock.exists() or lock.read_text(encoding="utf-8").split()[0] != cb_sha:
            print("REFUSED: codebook is not locked, or changed since it was locked "
                  "(python ops/scripts/relabel_codebook_check.py --lock)")
            return 2
    if ph == "p3r":
        for r in read_rows(base / "rewrite_targets.csv"):
            if r["action"] == "rewrite":
                wanted.setdefault(r["id"], set()).add(r["section"])

    m = load_manifest()
    rec = m.setdefault("pilot" if a.pilot else "phases", {}).setdefault(ph, {})
    hashes = prompt_hashes(ph)
    if a.start:
        has_valid = any((od / f"{t}.json").exists() for t in ids)
        if rec.get("prompt_sha256") and rec["prompt_sha256"] != hashes and has_valid:
            print("REFUSED: prompt/schema changed after valid outputs exist for this phase. "
                  "Ask the user: move out/<phase>/ aside and restart, or revert the prompt.")
            return 2
        rec.setdefault("started_at", now())
        rec.update({"model_id": cfg["model_id"], "agent_model": cfg["agent_model"], "prompt_sha256": hashes,
                    "scripts_sha256_16": script_hashes(), "n_ids": len(ids)})
        if cb_sha:
            rec["codebook_sha256"] = cb_sha
    elif rec.get("prompt_sha256") and rec["prompt_sha256"] != hashes:
        print("WARNING: prompt/schema hash differs from the one recorded at phase start")

    for tid in a.mark_missing:
        if not (od / f"{tid}.json").exists():
            n = attempts(od, tid) + 1
            (od / f"{tid}.invalid{n}.json").write_text('{"error": "subagent wrote no output"}\n', encoding="utf-8")
            (od / f"{tid}.error.txt").write_text("no output file was written\n", encoding="utf-8")

    rows, queue, flagged = [], [], []
    for tid in ids:
        p = od / f"{tid}.json"
        if not p.exists():
            n_att = attempts(od, tid)
            status = "flagged" if n_att >= cfg["max_attempts"] else "missing"
            rows.append({"id": tid, "status": status, "attempts": n_att, "n_warn": 0, "messages": ""})
            (flagged if status == "flagged" else queue).append(tid)
            continue
        c = Check(tid, cfg)
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            d = None
            c.err(f"invalid JSON: {ascii(e)}")
        if isinstance(d, dict):
            if d.get("id") != tid:
                c.err(f"id field {ascii(d.get('id'))!r} != {tid}")
            if d.get("phase") != ph:
                c.err(f"phase field {ascii(d.get('phase'))!r} != {ph}")
            extra = set(d) - ALLOWED_KEYS[ph]
            if extra:
                c.err(f"unexpected top-level keys {sorted(map(ascii, extra))}")
            if ph == "p1":
                check_p1(c, d)
            elif ph in ("p3", "p4"):
                check_p3(c, d, codebook, cb_sha)
            else:
                check_p3r(c, d, wanted.get(tid, set()))
        elif d is not None:
            c.err("top level is not a JSON object")
        if c.errors:
            n_att = attempts(od, tid) + (0 if a.no_move else 1)
            if not a.no_move:
                p.rename(od / f"{tid}.invalid{n_att}.json")
                (od / f"{tid}.error.txt").write_text("\n".join(c.errors) + "\n", encoding="utf-8")
            status = "flagged" if n_att >= cfg["max_attempts"] else "invalid"
            (flagged if status == "flagged" else queue).append(tid)
        else:
            n_att, status = attempts(od, tid), ("valid_warn" if c.warns else "valid")
        rows.append({"id": tid, "status": status, "attempts": n_att, "n_warn": len(c.warns),
                     "messages": " | ".join(map(ascii, c.errors + c.warns))})

    write_rows(base / f"status_{ph}.csv", ["id", "status", "attempts", "n_warn", "messages"], rows)
    (base / f"queue_{ph}.txt").write_text("".join(f"{t}\n" for t in queue), encoding="utf-8")
    write_rows(base / f"flagged_{ph}.csv", ["id", "status", "attempts", "n_warn", "messages"],
               [r for r in rows if r["status"] == "flagged"])
    cnt = {}
    for r in rows:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    n_valid = cnt.get("valid", 0) + cnt.get("valid_warn", 0)
    rec.update({"last_validated_at": now(), "n_valid": n_valid, "n_flagged": len(flagged)})
    if n_valid == len(ids):
        rec.setdefault("completed_at", now())
    save_manifest(m)

    print(f"phase {ph} pilot={a.pilot}: {len(ids)} ids | " + ", ".join(f"{k}={v}" for k, v in sorted(cnt.items())))
    print(f"queue {len(queue)} -> {(base / f'queue_{ph}.txt').name}; flagged {len(flagged)}")
    for r in rows:
        if r["status"] in ("invalid", "flagged", "valid_warn"):
            print(f"  {r['id']} {r['status']}: {r['messages'][:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

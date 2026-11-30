#!/usr/bin/env python3
"""cross_model_check.py - cross-model agreement: label the p4 stability sample with a second model family
(Claude, via the `claude` CLI) using the SAME p4 prompt, excerpt and locked codebook as the Codex runs, then
compare with the Codex labels (p3 = labels_v2, p4 = Codex re-run).

  run    : one headless `claude -p` call per thesis (no tools, no settings, no MCP, empty working folder,
           strict JSON schema = the Codex p4 schema). Each answer goes through the same checks as
           relabel_validate.py (codebook labels, verbatim evidence); an invalid answer is retried with the
           errors (max_attempts from ops/config.yaml). Skips ids that already have a valid output.
  report : pooled Cohen's kappa over (thesis x label) presence, exact-set agreement and mean Jaccard per
           dimension (same definitions as relabel_checks.py (b)) for Claude vs Codex p3, Claude vs Codex p4,
           and Codex p3 vs p4 as the within-model reference -> ops/relabel/cross_model/report_<tag>.md.
Measures consistency across model families, not correctness. ASCII-only stdout.

Usage: python ops/scripts/cross_model_check.py run [--model claude-sonnet-5-5] [--tag sonnet] [--parallel 3]
       python ops/scripts/cross_model_check.py report [--tag sonnet]
"""
from __future__ import annotations
import argparse
import csv
import json
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from relabel_checks import DIMS, jaccard, kappa, load_p3
from relabel_codex_run import CODEX_PROMPTS, build_prompt, finish_answer
from relabel_common import (PHASE_FILES, RELABEL_DIR, codebook_dir, codebook_sha256, now, parse_codebook, read_rows,
                            relabel_cfg)
from relabel_validate import Check, check_p3

CM_DIR = RELABEL_DIR / "cross_model"
CWD = CM_DIR / "cwd"  # empty working folder: the model sees nothing of the repository
LOG_FIELDS = ["id", "attempt", "started", "seconds", "exit", "input_tokens", "output_tokens", "cost_usd", "result"]
PHASE = "p4"  # same prompt as the Codex stability re-run
LOCK = threading.Lock()


def sample_ids() -> list[str]:
    return [r["id"] for r in read_rows(RELABEL_DIR / "p4_sample.csv")]


def validate_one(tid: str, d, cfg, cb, cb_sha) -> list[str]:
    c = Check(tid, cfg)
    if not isinstance(d, dict):
        return ["answer is not a JSON object"]
    if d.get("id") != tid:
        c.err(f"id field != {tid}")
    if d.get("phase") != PHASE:
        c.err(f"phase field != {PHASE}")
    check_p3(c, d, cb, cb_sha)
    return c.errors


def run_one(exe, model, tid, od, cfg, cb, cb_sha, logcsv) -> str:
    schema = (CODEX_PROMPTS / PHASE_FILES[PHASE][1]).read_text(encoding="utf-8")
    prev = ""
    for attempt in range(1, cfg["max_attempts"] + 1):
        cmd = [exe, "-p", "--model", model, "--output-format", "json", "--json-schema", schema, "--tools", "",
               "--setting-sources", "", "--strict-mcp-config"]
        t0, started = time.time(), now()
        try:
            p = subprocess.run(cmd, input=build_prompt(PHASE, tid, prev).encode("utf-8"), capture_output=True,
                               cwd=CWD, timeout=cfg["codex_timeout_s"])
            code, out = p.returncode, p.stdout.decode("utf-8-sig", "replace")
        except subprocess.TimeoutExpired:
            code, out = "timeout", ""
        try:
            env = json.loads(out)
        except json.JSONDecodeError:
            env = {}
        usage = env.get("usage") or {}
        data = env.get("structured_output")
        if data is None and isinstance(env.get("result"), str):
            try:
                data = json.loads(env["result"])
            except json.JSONDecodeError:
                data = None
        errs = validate_one(tid, finish_answer(PHASE, data), cfg, cb, cb_sha) if data is not None else ["no output"]
        result = "ok" if not errs else "invalid"
        row = {"id": tid, "attempt": attempt, "started": started, "seconds": round(time.time() - t0, 1), "exit": code,
               "input_tokens": usage.get("input_tokens", ""), "output_tokens": usage.get("output_tokens", ""),
               "cost_usd": env.get("total_cost_usd", ""), "result": result}
        with LOCK:
            new = not logcsv.exists()
            with logcsv.open("a", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
                if new:
                    w.writeheader()
                w.writerow(row)
        if data is not None:
            name = f"{tid}.json" if not errs else f"{tid}.invalid{attempt}.json"
            (od / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if not errs:
            return "ok"
        prev = "; ".join(errs)
        if env.get("is_error") and "limit" in str(env.get("result", "")).lower():
            return "limited"
    return "flagged"


def run(model: str, tag: str, parallel: int) -> int:
    exe = shutil.which("claude")
    if not exe:
        sys.exit("claude CLI not found on PATH")
    cfg = relabel_cfg()
    cbd = codebook_dir(False)
    cb, cb_sha = parse_codebook(cbd), codebook_sha256(cbd)
    od = CM_DIR / tag
    od.mkdir(parents=True, exist_ok=True)
    CWD.mkdir(parents=True, exist_ok=True)
    todo = [t for t in sample_ids() if not (od / f"{t}.json").exists()]
    (od / "run_info.json").write_text(json.dumps({"at": now(), "model": model, "phase_prompt": PHASE,
                                                  "codebook_sha256": cb_sha, "n_ids": len(sample_ids())},
                                                 indent=2) + "\n", encoding="utf-8")
    print(f"model {model} | tag {tag} | to run {len(todo)}/{len(sample_ids())} | parallel {parallel}", flush=True)
    tally, t0 = {}, time.time()
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        futs = {pool.submit(run_one, exe, model, t, od, cfg, cb, cb_sha, CM_DIR / f"{tag}_log.csv"): t for t in todo}
        for i, fu in enumerate(as_completed(futs), 1):
            try:
                res = fu.result()
            except Exception as e:  # noqa: BLE001
                res = "error:" + type(e).__name__
            tally[res] = tally.get(res, 0) + 1
            print(f"[{i:>3}/{len(todo)}] {' '.join(f'{k}={v}' for k, v in sorted(tally.items()))} | "
                  f"{(time.time() - t0) / i:5.1f} s/thesis | last: {futs[fu]} {res}", flush=True)
    return 0


def load_dir(tag: str) -> dict[str, dict[str, set]]:
    out = {}
    for t in sample_ids():
        p = CM_DIR / tag / f"{t}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            out[t] = {"topics": {x["label"] for x in d["topics"]}, "methods": {x["label"] for x in d["methods"]},
                      "triz": {"none"} if d["triz"] in ("none", []) else {x["principle"] for x in d["triz"]}}
    return out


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


def report(tag: str) -> int:
    cl, p3, p4 = load_dir(tag), load_p3("p3", False), load_p3("p4", False)
    info = json.loads((CM_DIR / tag / "run_info.json").read_text(encoding="utf-8"))
    rows = [(f"{tag} vs Codex p3 (labels_v2)", *compare(cl, p3)), (f"{tag} vs Codex p4 (re-run)", *compare(cl, p4)),
            ("Codex p3 vs Codex p4 (within-model reference)", *compare(p3, p4))]
    md = ["# Cross-model agreement", "", f"Generated {now()} by cross_model_check.py. Second model: `{info['model']}` "
          f"(Claude CLI, no tools), same `{PHASE}` prompt, excerpts and locked codebook "
          f"(sha256 {info['codebook_sha256'][:12]}) as the Codex runs. Sample: the p4 stability sample "
          f"({len(sample_ids())} theses); valid {tag} outputs: {len(cl)}.", "",
          "Pooled Cohen's kappa over (thesis x label) presence; TRIZ \"none\" counts as its own label. "
          "This measures consistency across model families, not correctness.", "",
          "| comparison | n | dimension | pooled kappa | exact-set agreement | mean Jaccard |",
          "|---|---:|---|---:|---:|---:|"]
    for name, n, res in rows:
        for dim in DIMS:
            k, ex, mj = res[dim]
            md.append(f"| {name} | {n} | {dim} | {k:.3f} | {ex:.1%} | {mj:.3f} |")
            print(f"{name[:34]:34s} n={n:2d} {dim:7s}: kappa={k:.3f} exact={ex:.1%} jaccard={mj:.3f}")
    applic = [(int("none" not in cl[t]["triz"]), int("none" not in p3[t]["triz"])) for t in sorted(set(cl) & set(p3))]
    if applic:
        ag = sum(a == b for a, b in applic) / len(applic)
        md += ["", f"TRIZ applicability (yes/no), {tag} vs p3: agreement {ag:.1%}, kappa {kappa(applic):.3f}; "
               f"'yes' rate {tag} {sum(a for a, _ in applic) / len(applic):.1%}, p3 "
               f"{sum(b for _, b in applic) / len(applic):.1%}."]
        print(f"TRIZ applicability {tag} vs p3: agreement {ag:.1%} kappa {kappa(applic):.3f}")
    log = read_rows(CM_DIR / f"{tag}_log.csv") if (CM_DIR / f"{tag}_log.csv").exists() else []
    if log:
        md += ["", f"Calls: {len(log)} ({sum(r['result'] == 'ok' for r in log)} valid on the attempt they were made); "
               f"mean {sum(float(r['seconds']) for r in log) / len(log):.0f} s per call."]
    out = CM_DIR / f"report_{tag}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(RELABEL_DIR.parent.parent).as_posix()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--tag", default="sonnet")
    ap.add_argument("--parallel", type=int, default=3)
    a = ap.parse_args()
    return run(a.model, a.tag, a.parallel) if a.cmd == "run" else report(a.tag)


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""relabel_codex_run.py - run one relabelling phase with Codex (`codex exec`), one fresh run per thesis.

Each thesis gets its own non-interactive `codex exec` run: the prompt is prompts/codex/<template> with the
thesis excerpt (and, for later phases, the codebook / note sections) pasted in, so Codex needs no file access.
The run uses a read-only sandbox, an empty working folder, no user config (no MCP add-ons), the pinned model and
effort from ops/config.yaml (relabel.model_id, codex_effort), and a strict JSON output schema. The answer is
written to ops/relabel/out/<phase>/<id>.json and checked by relabel_validate.py (same rules as before); invalid
outputs are retried once with the validator's message, then flagged. Resumable: valid outputs are skipped.

  python ops/scripts/relabel_codex_run.py --phase p1            # run / resume a phase
  python ops/scripts/relabel_codex_run.py --phase p1 --status   # progress summary only
  python ops/scripts/relabel_codex_run.py --phase p1 --test     # model test: ops/relabel/model_test ids -> model_test/codex/
  options: --limit N (stop after N theses this round), --parallel N

Logs: ops/relabel/codex_log.csv (one row per run: seconds, tokens, exit code), ops/relabel/logs/<phase>/<id>.jsonl
(Codex event stream). ASCII-only stdout; Thai only ever goes to files and to Codex's stdin.
"""
from __future__ import annotations
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from common import REPO_ROOT
from relabel_common import (PHASE_FILES, PROMPTS_DIR, RELABEL_DIR, SECTIONS_DIR, load_manifest, now, out_dir,
                            TRIZ_REF, codebook_sha256, prompt_hashes, read_ids, read_rows, relabel_cfg, save_manifest, sha256_file)

CODEX_PROMPTS = PROMPTS_DIR / "codex"
TEST_DIR = RELABEL_DIR / "model_test"
CWD = RELABEL_DIR / "codex_cwd"  # empty working folder: Codex sees nothing of the repository
LOG_FIELDS = ["phase", "id", "attempt", "started", "seconds", "exit", "input_tokens", "cached_input_tokens",
              "output_tokens", "result"]
_lock = threading.Lock()
# Usage-limit handling: a run that fails on a plan/rate limit is not an attempt; all workers pause and retry.
LIMIT_RE = re.compile(r"usage limit|rate limit|rate_limit|too many requests|limit reached|usage_limit", re.I)
LIMIT_WAIT_S = 2700  # 45 min between retries while a Codex usage limit is active
_pause_until = 0.0


def codex_exe() -> str:
    exe = shutil.which("codex.exe") or shutil.which("codex")
    if not exe:
        sys.exit("codex CLI not found on PATH")
    return exe


def codex_version(exe: str) -> str:
    try:
        return subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def build_prompt(phase: str, tid: str, prev_errors: str) -> str:
    tmpl = CODEX_PROMPTS / PHASE_FILES[phase][0]
    if not tmpl.exists():
        sys.exit(f"missing Codex template prompts/codex/{tmpl.name} for phase {phase}")
    text = tmpl.read_text(encoding="utf-8").replace("{ID}", tid).replace("{PHASE}", phase)
    parts = [text, ""]
    if prev_errors:
        parts.append(f"PREVIOUS_ERRORS={prev_errors}\n")
    parts += ["<excerpt>", (SECTIONS_DIR / f"{tid}.md").read_text(encoding="utf-8"), "</excerpt>"]
    if phase in ("p3", "p4"):
        cbd = REPO_ROOT / "codebook"
        parts += ["<topics_codebook>", (cbd / "topics.md").read_text(encoding="utf-8"), "</topics_codebook>",
                  "<methods_codebook>", (cbd / "methods.md").read_text(encoding="utf-8"), "</methods_codebook>",
                  "<triz_codebook>", TRIZ_REF.read_text(encoding="utf-8"), "</triz_codebook>"]
    elif phase != "p1":
        sys.exit(f"phase {phase}: prompt assembly is added once its Codex template is written")
    return "\n".join(parts)


def finish_answer(phase: str, data):
    """Map the strict-schema answer to the validator's format (p3/p4: triz [] -> "none"; stamp the codebook hash)."""
    if phase in ("p3", "p4") and isinstance(data, dict):
        data["codebook_sha256"] = codebook_sha256(REPO_ROOT / "codebook")
        if data.get("triz") == []:
            data["triz"] = "none"
        elif not str(data.get("triz_none_reason", "")).strip():
            data.pop("triz_none_reason", None)
    return data


def usage_from_events(lines: list[str]) -> dict:
    """Last token-usage record in the Codex JSONL event stream (field names searched generically)."""
    best = {}

    def walk(o):
        nonlocal best
        if isinstance(o, dict):
            if "input_tokens" in o or "output_tokens" in o:
                best = o
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for ln in lines:
        try:
            walk(json.loads(ln))
        except json.JSONDecodeError:
            pass
    return {k: best.get(k, "") for k in ("input_tokens", "cached_input_tokens", "output_tokens")}


def run_one(exe, phase, tid, od: Path, logdir: Path, logcsv: Path, cfg, attempt) -> str:
    """Run one thesis; while Codex reports a usage/rate limit, pause every worker and retry (not an attempt)."""
    global _pause_until
    while True:
        wait = _pause_until - time.time()
        if wait > 0:
            time.sleep(wait)
            continue
        res = _run_once(exe, phase, tid, od, logdir, logcsv, cfg, attempt)
        if res != "limited":
            return res
        with _lock:
            if _pause_until < time.time():
                _pause_until = time.time() + LIMIT_WAIT_S
                print(f"usage limit reached at {now()[11:19]} (last: {tid}); pausing, retry every "
                      f"{LIMIT_WAIT_S // 60} min. Leave this running; a Codex reset also resumes it.", flush=True)


def _run_once(exe, phase, tid, od: Path, logdir: Path, logcsv: Path, cfg, attempt) -> str:
    err_file = od / f"{tid}.error.txt"
    prev = "; ".join(err_file.read_text(encoding="utf-8").split("\n")).strip("; ") if err_file.exists() else ""
    prompt = build_prompt(phase, tid, prev)
    last = od / f"{tid}.last.txt"
    cmd = [exe, "exec", "-m", cfg["model_id"], "-c", f'model_reasoning_effort="{cfg["codex_effort"]}"',
           "--sandbox", "read-only", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral",
           "-C", str(CWD), "--output-schema", str(CODEX_PROMPTS / PHASE_FILES[phase][1]),
           "-o", str(last), "--json", "--color", "never", "-"]
    t0, started = time.time(), now()
    try:
        p = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=cfg["codex_timeout_s"])
        code, out = p.returncode, p.stdout.decode("utf-8", "replace")
        errtxt = p.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        code, out, errtxt = "timeout", "", "timeout"
    secs = round(time.time() - t0, 1)
    lines = out.splitlines()
    (logdir / f"{tid}.jsonl").write_text(out + ("\n#stderr\n" + errtxt if errtxt.strip() else ""), encoding="utf-8")
    result = "no-output"
    if last.exists():
        raw = last.read_text(encoding="utf-8").strip()
        last.unlink()
        if raw.startswith("```"):
            raw = raw.strip("`").split("\n", 1)[-1]
        try:
            data = finish_answer(phase, json.loads(raw))
            (od / f"{tid}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result = "ok"
        except json.JSONDecodeError:
            (od / f"{tid}.json").write_text(raw + "\n", encoding="utf-8")  # the validator marks it invalid
            result = "bad-json"
    errors = " ".join(ln for ln in lines if '"error"' in ln or "turn.failed" in ln) + errtxt
    if result == "no-output" and LIMIT_RE.search(errors):
        result = "limited"
    row = {"phase": phase, "id": tid, "attempt": attempt, "started": started, "seconds": secs, "exit": code,
           **usage_from_events(lines), "result": result}
    with _lock:
        new = not logcsv.exists()
        with logcsv.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)
    return result


def run_batch(exe, phase, ids, od, logdir, logcsv, cfg, parallel, attempt_of) -> None:
    od.mkdir(parents=True, exist_ok=True)
    logdir.mkdir(parents=True, exist_ok=True)
    CWD.mkdir(parents=True, exist_ok=True)
    total, done, t0 = len(ids), 0, time.time()
    tally = {}
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        futs = {pool.submit(run_one, exe, phase, t, od, logdir, logcsv, cfg, attempt_of(t)): t for t in ids}
        for fu in as_completed(futs):
            tid = futs[fu]
            try:
                res = fu.result()
            except Exception as e:  # noqa: BLE001
                res = "error:" + type(e).__name__
            done += 1
            tally[res] = tally.get(res, 0) + 1
            el = time.time() - t0
            eta = el / done * (total - done)
            print(f"{phase} [{done:>3}/{total}] {' '.join(f'{k}={v}' for k, v in sorted(tally.items()))} | "
                  f"{el / done:5.1f} s/thesis (wall) | ETA {int(eta // 60)}m{int(eta % 60):02d}s | last: {tid} {res}",
                  flush=True)


def validate(phase, start=False) -> int:
    cmd = [sys.executable, str(REPO_ROOT / "ops" / "scripts" / "relabel_validate.py"), "--phase", phase]
    if start:
        cmd.append("--start")
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(p.stdout.strip().splitlines()[0] if p.stdout.strip() else p.stderr.strip()[:300])
    for ln in p.stdout.strip().splitlines()[1:3]:
        print(ln)
    return p.returncode


def status(phase: str, test: bool, tag: str = "codex") -> int:
    logcsv = TEST_DIR / f"{tag}_log.csv" if test else RELABEL_DIR / "codex_log.csv"
    rows = [r for r in read_rows(logcsv) if r["phase"] == phase]
    if test:
        ids = read_ids(TEST_DIR / "ids.csv")
        od = TEST_DIR / tag
        print(f"test {tag} {phase}: outputs {sum((od / f'{t}.json').exists() for t in ids)}/{len(ids)}")
    else:
        st = read_rows(RELABEL_DIR / f"status_{phase}.csv")
        cnt = {}
        for r in st:
            cnt[r["status"]] = cnt.get(r["status"], 0) + 1
        print(f"{phase}: " + (", ".join(f"{k}={v}" for k, v in sorted(cnt.items())) or "not started"))
    if rows:
        secs = [float(r["seconds"]) for r in rows if r["seconds"]]
        toks = [int(r["input_tokens"]) + int(r["output_tokens"]) for r in rows
                if str(r["input_tokens"]).isdigit() and str(r["output_tokens"]).isdigit()]
        print(f"codex runs {len(rows)}; mean {sum(secs) / len(secs):.0f} s per run; "
              + (f"mean tokens {sum(toks) / len(toks):,.0f} per run; total {sum(toks):,}" if toks else "tokens n/a"))
    return 0


# --------------------------------------------------------------------------- #
# Phase p2: one Codex call per dimension over the pooled p1 phrases
# --------------------------------------------------------------------------- #
P2_TIMEOUT_S = 2400


def codex_call(exe, cfg, prompt: str, schema: Path, tag: str, logdir: Path, timeout: int):
    """One `codex exec` run with the standard isolation flags; returns (parsed JSON or None, usage)."""
    last = logdir / f"{tag}.last.txt"
    cmd = [exe, "exec", "-m", cfg["model_id"], "-c", f'model_reasoning_effort="{cfg["codex_effort"]}"',
           "--sandbox", "read-only", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral",
           "-C", str(CWD), "--output-schema", str(schema), "-o", str(last), "--json", "--color", "never", "-"]
    try:
        pr = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=timeout)
        out, err = pr.stdout.decode("utf-8", "replace"), pr.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        out, err = "", "timeout"
    (logdir / f"{tag}.jsonl").write_text(out + ("\n#stderr\n" + err if err.strip() else ""), encoding="utf-8")
    use = usage_from_events(out.splitlines())
    if not last.exists():
        if LIMIT_RE.search(err + out):
            print("usage limit reached; re-run this command after the Codex window resets")
        return None, use
    raw = last.read_text(encoding="utf-8").strip()
    last.unlink()
    try:
        return json.loads(raw), use
    except json.JSONDecodeError:
        return None, use


P2_ONE_CALL_MAX = 800   # above this many phrases a dimension is clustered in two steps (design, then map)
P2_CHUNK = 200


def map_in_chunks(exe, cfg, d: dict, phrases: list[str], dim: str, logdir: Path) -> None:
    """Step B of p2: map pool phrases to the designed clusters, P2_CHUNK phrases per Codex call."""
    labels = "\n".join(f"- {c['slug']}: {c['definition']} Include: {c['include']} Exclude: {c['exclude']}"
                       for c in d["clusters"])
    by_slug = {c["slug"]: c for c in d["clusters"]}
    schema = CODEX_PROMPTS / "schema_p2_map.json"
    for k in range(0, len(phrases), P2_CHUNK):
        chunk = phrases[k:k + P2_CHUNK]
        prompt = (f"You map open-coding phrases ({dim}) of Thai undergraduate engineering theses to a fixed codebook. "
                  "Assign EACH phrase below to exactly one cluster slug, by meaning, following the definitions and the "
                  "include/exclude criteria. Copy each phrase exactly as written. Do not run commands or read files. "
                  "Reply with only the JSON object of the schema.\n\n<clusters>\n" + labels +
                  "\n</clusters>\n<phrases>\n" + "\n".join(chunk) + "\n</phrases>\n")
        res, use = codex_call(exe, cfg, prompt, schema, f"p2_{dim}_map{k // P2_CHUNK + 1}", logdir, P2_TIMEOUT_S)
        n = 0
        for a in (res or {}).get("assignments", []):
            c = by_slug.get(a.get("slug"))
            if c is not None and a.get("phrase") in chunk:
                c["phrases"].append(a["phrase"])
                n += 1
        print(f"p2 {dim}: map chunk {k // P2_CHUNK + 1}: {n}/{len(chunk)} assigned, tokens {use}", flush=True)


def run_p2(exe, ver, cfg) -> int:
    pool = read_rows(RELABEL_DIR / "raw_pool.csv")
    if not pool:
        print("no raw_pool.csv; run python ops/scripts/relabel_pool.py first")
        return 1
    n_theses = len({i for r in pool for i in r["ids"].split(";") if i})
    od, logdir = out_dir("p2", False), RELABEL_DIR / "logs" / "p2"
    for d_ in (od, logdir, CWD):
        d_.mkdir(parents=True, exist_ok=True)
    tmpl = (CODEX_PROMPTS / "p2_codebook_clustering.md").read_text(encoding="utf-8")
    schema = CODEX_PROMPTS / "schema_p2.json"
    params = {"N_THESES": n_theses, "MIN_LABELS": cfg["codebook_min_labels"], "MAX_LABELS": cfg["codebook_max_labels"],
              "MAX_SHARE": cfg["codebook_max_share"], "MIN_THESES": cfg["codebook_min_theses"]}
    draft = {"phase": "p2", "n_theses": n_theses, "notes": ""}
    for dim in ("topics", "methods"):
        rows = sorted((r for r in pool if r["dimension"] == dim), key=lambda r: (-int(r["n_theses"]), r["phrase"]))
        wanted = [r["phrase"] for r in rows]
        res = od / f"draft_{dim}.json"
        d = json.loads(res.read_text(encoding="utf-8")) if res.exists() else None
        if d is None:
            body = tmpl.replace("{DIMENSION}", dim)
            for k, v in params.items():
                body = body.replace("{" + k + "}", str(v))
            prompt = (body + "\n<pool>\n" + "\n".join(f"{r['phrase']} | {r['n_theses']} | {r['ids']}" for r in rows)
                      + "\n</pool>\n")
            two_step = len(rows) > P2_ONE_CALL_MAX
            if two_step:  # step A: design the clusters only; step B (below) maps the phrases in chunks
                prompt += ("\nNOTE FOR THIS CALL: the pool is too large to list every phrase in one answer. Return the "
                           "clusters with all fields but an EMPTY `phrases` list; every phrase is mapped to your clusters "
                           "in later calls, so design clusters that together cover the whole pool.\n")
            print(f"p2 {dim}: {len(rows)} phrases -> codex{' (step A: clusters only)' if two_step else ''} ...", flush=True)
            t0 = time.time()
            d, use = codex_call(exe, cfg, prompt, schema, f"p2_{dim}", logdir, P2_TIMEOUT_S)
            print(f"p2 {dim}: {time.time() - t0:.0f} s, tokens {use}", flush=True)
            if d is None:
                print(f"p2 {dim}: no valid answer (see ops/relabel/logs/p2/p2_{dim}.jsonl)")
                return 1
        if d["clusters"] and not any(c["phrases"] for c in d["clusters"]):
            map_in_chunks(exe, cfg, d, wanted, dim, logdir)  # step B
        # keep each pool phrase once (first cluster wins); drop phrases that are not in the pool
        known, seen = set(wanted), set()
        for c in d["clusters"]:
            kept = []
            for ph in c["phrases"]:
                if ph in known and ph not in seen:
                    kept.append(ph)
                    seen.add(ph)
            c["phrases"] = kept
        missing = [ph for ph in wanted if ph not in seen]
        if missing:  # one repair call: assign the unmapped phrases to the existing clusters
            print(f"p2 {dim}: {len(missing)} phrases unmapped -> repair call", flush=True)
            labels = "\n".join(f"{c['slug']}: {c['definition']}" for c in d["clusters"])
            prompt = (f"Assign each phrase below to exactly one of the existing {dim} clusters, by meaning. Do not run "
                      "commands or read files. Reply with only one JSON object matching the schema: phase \"p2\", "
                      f"dimension \"{dim}\", clusters = one entry per existing slug you use, with that slug and the "
                      "phrases (exactly as written) assigned to it; leave label, definition, include, exclude empty "
                      "and examples empty; notes may be empty.\n\n<clusters>\n" + labels
                      + "\n</clusters>\n<phrases>\n" + "\n".join(missing) + "\n</phrases>\n")
            fix, _ = codex_call(exe, cfg, prompt, schema, f"p2_{dim}_repair", logdir, P2_TIMEOUT_S)
            by_slug = {c["slug"]: c for c in d["clusters"]}
            for c in (fix or {}).get("clusters", []):
                if c.get("slug") in by_slug:
                    for ph in c.get("phrases", []):
                        if ph in known and ph not in seen:
                            by_slug[c["slug"]]["phrases"].append(ph)
                            seen.add(ph)
            missing = [ph for ph in wanted if ph not in seen]
            print(f"p2 {dim}: still unmapped after repair: {len(missing)}")
        res.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        draft[dim] = [c for c in d["clusters"] if c["phrases"]]
        draft["notes"] += f"[{dim}] {d.get('notes', '')} "
    (od / "codebook_draft.json").write_text(json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    m = load_manifest()
    m.setdefault("phases", {})["p2"] = {"at": now(), "engine": "codex", "codex_cli": ver, "model_id": cfg["model_id"],
                                        "codex_effort": cfg["codex_effort"], "n_theses": n_theses,
                                        "prompt_sha256": {**prompt_hashes("p2"),
                                                          "codex/schema_p2.json": sha256_file(schema)}}
    save_manifest(m)
    chk = REPO_ROOT / "ops" / "scripts" / "relabel_codebook_check.py"
    for arg in ("--render", "--check"):
        pr = subprocess.run([sys.executable, str(chk), arg], capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
        print(pr.stdout.strip()[:1500])
    rare_list(pool)
    print("next: review codebook/topics.md, methods.md, codebook_check.md and rare_topic_phrases.md")
    return 0


def rare_list(pool) -> None:
    """codebook/rare_topic_phrases.md: topic phrases used by 1-2 theses, under the label they were merged into."""
    cbd = REPO_ROOT / "codebook"
    canon = {(r["dimension"], r["phrase"]): r["canonical"] for r in read_rows(cbd / "raw_to_canonical.csv")}
    groups = {}
    for r in pool:
        if r["dimension"] == "topics" and int(r["n_theses"]) <= 2:
            groups.setdefault(canon.get(("topics", r["phrase"]), "(unmapped)"), []).append(f"{r['phrase']} ({r['ids']})")
    L = ["# Rare topic phrases (used by 1-2 theses) and the label each was merged into", "",
         "Scan for a real theme that no label fits: add a label before locking, or accept it as a limitation.", ""]
    for slug in sorted(groups):
        L += [f"## {slug} ({len(groups[slug])})", ""] + [f"- {x}" for x in sorted(groups[slug])] + [""]
    (cbd / "rare_topic_phrases.md").write_text("\n".join(L), encoding="utf-8")
    print(f"rare topic phrases: {sum(map(len, groups.values()))} under {len(groups)} labels "
          "-> codebook/rare_topic_phrases.md")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["p1", "p2", "p3", "p3r", "p4"])
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--parallel", type=int, default=0)
    ap.add_argument("--effort", default="", help="override relabel.codex_effort (test runs only)")
    ap.add_argument("--tag", default="codex", help="test output folder under ops/relabel/model_test/")
    a = ap.parse_args()
    if a.status:
        return status(a.phase, a.test, a.tag)
    cfg = relabel_cfg()
    if cfg.get("engine") != "codex":
        print("relabel.engine is not codex in ops/config.yaml")
        return 2
    if a.effort:
        if not a.test:
            print("--effort is for --test runs only; production effort comes from ops/config.yaml")
            return 2
        cfg["codex_effort"] = a.effort
    exe = codex_exe()
    ver = codex_version(exe)
    parallel = a.parallel or cfg["codex_parallel"]
    print(f"codex {ver} | model {cfg['model_id']} effort {cfg['codex_effort']} | parallel {parallel}")

    if a.test:
        ids = read_ids(TEST_DIR / "ids.csv")
        od, logdir = TEST_DIR / a.tag, TEST_DIR / f"logs_{a.tag}"
        ids = [t for t in ids if not (od / f"{t}.json").exists()][: a.limit or None]
        info = {"at": now(), "tag": a.tag, "codex_cli": ver, "model": cfg["model_id"], "effort": cfg["codex_effort"],
                "template": "prompts/codex/" + PHASE_FILES[a.phase][0]}
        TEST_DIR.mkdir(parents=True, exist_ok=True)
        (TEST_DIR / f"{a.tag}_run_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        run_batch(exe, a.phase, ids, od, logdir, TEST_DIR / f"{a.tag}_log.csv", cfg, parallel, lambda t: 1)
        print(f"done; next: python ops/scripts/relabel_model_test.py report --cand {a.tag}")
        return 0

    if a.phase == "p2":
        return run_p2(exe, ver, cfg)
    od, logdir = out_dir(a.phase, False), RELABEL_DIR / "logs" / a.phase
    if validate(a.phase, start=True) == 2:
        return 2
    m = load_manifest()
    m.setdefault("phases", {}).setdefault(a.phase, {}).update(
        {"engine": "codex", "codex_cli": ver, "codex_effort": cfg["codex_effort"], "codex_parallel": parallel})
    save_manifest(m)
    for rnd in range(cfg["max_attempts"]):
        queue = [t for t in (RELABEL_DIR / f"queue_{a.phase}.txt").read_text(encoding="utf-8").split() if t]
        queue = queue[: a.limit or None]
        if not queue:
            break
        print(f"round {rnd + 1}: {len(queue)} theses")
        attempts = lambda t: len(list(od.glob(f"{t}.invalid*.json"))) + 1
        run_batch(exe, a.phase, queue, od, logdir, RELABEL_DIR / "codex_log.csv", cfg, parallel, attempts)
        missing = [t for t in queue if not (od / f"{t}.json").exists()]
        if missing:
            subprocess.run([sys.executable, str(REPO_ROOT / "ops" / "scripts" / "relabel_validate.py"),
                            "--phase", a.phase, "--mark-missing", *missing], capture_output=True)
        validate(a.phase)
        if a.limit:
            break
    st = read_rows(RELABEL_DIR / f"status_{a.phase}.csv")
    n_valid = sum(r["status"].startswith("valid") for r in st)
    flagged = [r["id"] for r in st if r["status"] == "flagged"]
    if n_valid == len(st) or (not a.limit and not [t for t in (RELABEL_DIR / f"queue_{a.phase}.txt").read_text().split() if t]):
        with (REPO_ROOT / "wiki" / "log.md").open("a", encoding="utf-8") as f:
            f.write(f"\n## {now()[:10]} - Relabel phase {a.phase} via Codex ({n_valid}/{len(st)} valid)\n"
                    f"- model {cfg['model_id']} effort {cfg['codex_effort']} ({ver}), parallel {parallel}; flagged "
                    f"{', '.join(flagged) or 'none'}; outputs ops/relabel/out/{a.phase}/; runs ops/relabel/codex_log.csv. "
                    "No wiki notes changed.\n")
    print(f"phase {a.phase}: valid {n_valid}/{len(st)}, flagged {len(flagged)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

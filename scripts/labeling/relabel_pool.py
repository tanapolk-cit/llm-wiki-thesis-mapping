#!/usr/bin/env python3
"""relabel_pool.py - pool the p1 open-coding phrases for the p2 clustering prompt.

Reads every valid out/p1/<id>.json (status_p1.csv must say valid/valid_warn), applies the deterministic
normalisation in relabel_common.normalise_phrase (lowercase, trim, separators, singular head word) and writes:
  <base>/labels_raw.csv  id, dimension, raw_phrase, phrase, evidence      (one row per p1 phrase)
  <base>/raw_pool.csv    dimension, phrase, n_theses, ids, variants       (sorted by dimension, -n, phrase)
Usage: python ops/scripts/relabel_pool.py [--pilot]
"""
from __future__ import annotations
import argparse
import json
from collections import defaultdict

from relabel_common import base_dir, load_manifest, now, out_dir, read_rows, save_manifest, sha256_file, write_rows
from relabel_common import normalise_phrase


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    base, od = base_dir(a.pilot), out_dir("p1", a.pilot)
    status = read_rows(base / "status_p1.csv")
    valid = [r["id"] for r in status if r["status"] in ("valid", "valid_warn")]
    if len(valid) < len(status):
        print(f"WARNING: only {len(valid)}/{len(status)} p1 outputs are valid; pooling the valid ones")
    raw, pool = [], defaultdict(lambda: {"ids": set(), "variants": set()})
    for tid in valid:
        d = json.loads((od / f"{tid}.json").read_text(encoding="utf-8"))
        for dim in ("topics", "methods"):
            for it in d[dim]:
                ph = normalise_phrase(it["phrase"])
                raw.append({"id": tid, "dimension": dim, "raw_phrase": it["phrase"], "phrase": ph,
                            "evidence": it["evidence"]})
                pool[(dim, ph)]["ids"].add(tid)
                pool[(dim, ph)]["variants"].add(it["phrase"].strip())
    write_rows(base / "labels_raw.csv", ["id", "dimension", "raw_phrase", "phrase", "evidence"], raw)
    rows = [{"dimension": dim, "phrase": ph, "n_theses": len(v["ids"]), "ids": ";".join(sorted(v["ids"])),
             "variants": " | ".join(sorted(v["variants"]))} for (dim, ph), v in pool.items()]
    rows.sort(key=lambda r: (r["dimension"], -r["n_theses"], r["phrase"]))
    write_rows(base / "raw_pool.csv", ["dimension", "phrase", "n_theses", "ids", "variants"], rows)
    m = load_manifest()
    m.setdefault("pilot" if a.pilot else "phases", {}).setdefault("p2", {})["pool"] = {
        "built_at": now(), "n_theses": len(valid), "sha256": sha256_file(base / "raw_pool.csv")}
    save_manifest(m)
    for dim in ("topics", "methods"):
        n_raw = sum(1 for r in raw if r["dimension"] == dim)
        n_uni = sum(1 for r in rows if r["dimension"] == dim)
        print(f"{dim}: {n_raw} raw phrases -> {n_uni} unique after normalisation")
    print(f"wrote labels_raw.csv, raw_pool.csv under {base.name}/ from {len(valid)} theses")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

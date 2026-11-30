#!/usr/bin/env python3
"""build_label_graph.py - build the bipartite thesis<->label graph from thesis notes.

Reads every wiki/theses/*.md, extracts the canonical label sets (topics, methods, triz) from
frontmatter, and writes ops/label_graph.json:

    {
      "corpus_version": 1,
      "theses": { "t1004": {"title_th": "...", "extraction_status": "text_ok",
                             "topics": [...], "methods": [...], "triz": [...]} , ... },
      "label_backlinks": { "topic:soil-moisture": ["t1004", ...], "method:...": [...], "triz:25": [...] }
    }

Labels are namespaced (`topic:`, `method:`, `triz:`) so the same slug in different dimensions
never collides. This graph is the substrate for similarity, combination, and connectedness -
computed by discrete label overlap, NOT vector embeddings (no RAG).

Usage: python ops/scripts/build_label_graph.py [--out ops/label_graph.json]
"""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from pathlib import Path

from common import REPO_ROOT, WIKI_DIR, load_config, iter_theses, thesis_id_from_filename

DIMS = ("topics", "methods", "triz")
NS = {"topics": "topic", "methods": "method", "triz": "triz"}


def as_list(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="ops/label_graph.json")
    args = ap.parse_args()

    cfg = load_config()
    theses: dict[str, dict] = {}
    backlinks: dict[str, list[str]] = defaultdict(list)

    for path, fm, links, body in iter_theses(WIKI_DIR):
        tid = str(fm.get("id") or thesis_id_from_filename(path.name))
        if not tid:
            print(f"  WARN no id: {path.name}")
            continue
        rec = {
            "title_th": fm.get("title_th", ""),
            "extraction_status": fm.get("extraction_status", ""),
        }
        for dim in DIMS:
            labels = sorted(set(as_list(fm.get(dim))))
            rec[dim] = labels
            for lab in labels:
                backlinks[f"{NS[dim]}:{lab}"].append(tid)
        theses[tid] = rec

    out = {
        "corpus_version": cfg.get("corpus_version"),
        "theses": theses,
        "label_backlinks": {k: sorted(set(v)) for k, v in sorted(backlinks.items())},
    }
    out_path = REPO_ROOT / args.out
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote graph: {len(theses)} theses, {len(backlinks)} distinct labels -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

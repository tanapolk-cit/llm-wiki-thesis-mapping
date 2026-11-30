"""data_io.py - load the released data in place of the vault.

The original scripts read the thesis notes (wiki/theses/*.md), the raw excerpts and the run folders of the
private vault. This module gives them the same inputs from the files in data/:

  iter_theses()   -> yields (None, frontmatter, [], "") per thesis, built from data/theses.csv. Author, advisor and
                     source-path fields are not released; they are replaced by a placeholder when the note had a
                     value, so metadata_completeness.py counts the same missing fields.
  load_graph()    -> data/label_graph.json (thesis -> topics / methods / TRIZ labels).
  load_sets()     -> label sets of one labelling run (p3 = the released labels, p4 = same-model re-run,
                     sonnet = second model), read from data/model_outputs/ exactly as the vault scripts did.

Only input and output paths differ from the vault; the analysis code is unchanged. ASCII-only stdout.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA = REPO_ROOT / "data"
OUT = REPO_ROOT / "results" / "reproduced"
CODEBOOK_DIR = REPO_ROOT / "codebook"
OUTPUTS = DATA / "model_outputs"
P4_SAMPLE = REPO_ROOT / "reliability" / "consistency" / "p4_sample.csv"
RECORDED = "<recorded, not released>"


def now() -> str:  # = relabel_common.now
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read_rows(path: Path) -> list[dict]:  # = relabel_common.read_rows
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _val(s: str):
    return None if s == "" else s


def iter_theses():
    """Stand-in for common.iter_theses(): one frontmatter dict per thesis from data/theses.csv."""
    for r in read_rows(DATA / "theses.csv"):
        fm = {k: _val(v) for k, v in r.items() if not k.endswith("_recorded")}
        fm["keywords"] = json.loads(r["keywords"]) if r["keywords"] else []
        fm["authors"] = [RECORDED] if r["authors_recorded"] == "1" else []
        fm["advisors"] = [RECORDED] if r["advisors_recorded"] == "1" else []
        fm["source_pdf"] = RECORDED if r["source_pdf_recorded"] == "1" else None
        fm["source_text"] = RECORDED if r["source_text_recorded"] == "1" else None
        yield None, fm, [], ""


def load_graph(path: str = "data/label_graph.json") -> dict:  # = scoring.load_graph, released path
    return json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))


def load_outputs(tag: str) -> dict[str, dict]:
    """All answers of one run: data/model_outputs/<tag>.jsonl (one model answer per line, as the model wrote it;
    in the vault each answer was a separate out/<tag>/<id>.json file)."""
    out = {}
    with (OUTPUTS / f"{tag}.jsonl").open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            out[d["id"]] = d
    return out


def load_sets(tag: str) -> dict[str, dict[str, set]]:
    """p3 / p4: = relabel_checks.load_p3 (valid rows of status_<phase>.csv).
    sonnet: = cross_model_check.load_dir (the 50 ids of the p4 sample)."""
    out = {}
    ans = load_outputs(tag)
    if tag in ("p3", "p4"):
        for r in read_rows(OUTPUTS / f"status_{tag}.csv"):
            if r["status"] not in ("valid", "valid_warn"):
                continue
            d = ans[r["id"]]
            out[r["id"]] = {"topics": {x["label"] for x in d["topics"]}, "methods": {x["label"] for x in d["methods"]},
                            "triz": {"none"} if d["triz"] == "none" else {x["principle"] for x in d["triz"]}}
        return out
    for t in [r["id"] for r in read_rows(P4_SAMPLE)]:
        if t in ans:
            d = ans[t]
            out[t] = {"topics": {x["label"] for x in d["topics"]}, "methods": {x["label"] for x in d["methods"]},
                      "triz": {"none"} if d["triz"] in ("none", []) else {x["principle"] for x in d["triz"]}}
    return out


# --------------------------------------------------------------------------- codebook (= relabel_common)
FIELD_RE = re.compile(r"^- (label|definition|include|exclude|examples):\s*(.*)$")


def parse_codebook_file(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    cur = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## (\S+)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = {}
            continue
        if cur:
            f = FIELD_RE.match(line.strip())
            if f:
                out[cur][f.group(1)] = f.group(2).strip()
    return out


def parse_codebook(d: Path) -> dict[str, dict]:
    return {"topics": parse_codebook_file(d / "topics.md"), "methods": parse_codebook_file(d / "methods.md")}


def codebook_sha256(d: Path) -> str:
    """One hash over the three codebook files (order fixed) - the value written to codebook/LOCKED."""
    h = hashlib.sha256()
    for p in [d / "topics.md", d / "methods.md", d / "raw_to_canonical.csv"]:
        h.update(p.name.encode())
        h.update(p.read_bytes() if p.exists() else b"")
    return h.hexdigest()

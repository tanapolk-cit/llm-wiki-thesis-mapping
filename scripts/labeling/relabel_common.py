#!/usr/bin/env python3
"""relabel_common.py - shared helpers for the Layer 2 relabelling scripts (stdlib only).

See spec/relabel-plan.md and prompts/RUNBOOK.md. Provides:
  - relabel_cfg(): the `relabel:` block of ops/config.yaml.
  - base_dir(pilot) / out_dir(phase, pilot): ops/relabel/ or ops/relabel/pilot/.
  - phase_ids(phase, pilot): the ordered ID list a phase must cover.
  - norm_ws(), evidence_match(): verbatim-evidence check against raw/sections/<id>.md.
  - normalise_phrase(): deterministic p1 phrase normalisation for pooling.
  - parse_codebook(dir): codebook/topics.md + methods.md -> {dimension: {slug: fields}}.
  - narrative_sections(body): the four rewritable note sections, keyed by English name.
  - manifest helpers: sha256_file(), load_manifest(), save_manifest().

All printing stays ASCII; Thai is only ever written to files.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import unicodedata
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

from common import REPO_ROOT, load_config

RELABEL_DIR = REPO_ROOT / "ops" / "relabel"
PILOT_DIR = RELABEL_DIR / "pilot"
PROMPTS_DIR = REPO_ROOT / "prompts"
SECTIONS_DIR = REPO_ROOT / "raw" / "sections"
CODEBOOK_DIR = REPO_ROOT / "codebook"
MANIFEST = RELABEL_DIR / "run_manifest.json"
TRIZ_REF = REPO_ROOT / "wiki" / "reference" / "triz-reference.md"

PHASES = ("p1", "p2", "p3", "p3r", "p4")
PHASE_FILES = {  # phase -> (prompt template, schema)
    "p1": ("p1_open_coding.md", "schema_p1.json"),
    "p2": ("p2_codebook_clustering.md", None),
    "p3": ("p3_assignment.md", "schema_p3.json"),
    "p4": ("p3_assignment.md", "schema_p3.json"),  # p4 = p3 re-run in a different order
    "p3r": ("p3r_rewrite.md", "schema_p3r.json"),
}

# Narrative note sections that p3r may rewrite: English key -> heading regex (Thai heading kept verbatim).
NARRATIVE = {
    "Summary": re.compile(r"^## .*\(Summary\)\s*$", re.M),
    "Objective / Problem": re.compile(r"^## .*\(Objective / Problem\)\s*$", re.M),
    "Methodology": re.compile(r"^## .*\(Methodology\)\s*$", re.M),
    "Key Results": re.compile(r"^## .*\(Key Results\)\s*$", re.M),
}


def relabel_cfg() -> dict:
    return load_config()["relabel"]


def base_dir(pilot: bool) -> Path:
    return PILOT_DIR if pilot else RELABEL_DIR


def out_dir(phase: str, pilot: bool) -> Path:
    return base_dir(pilot) / "out" / phase


def codebook_dir(pilot: bool) -> Path:
    return PILOT_DIR / "codebook" if pilot else CODEBOOK_DIR


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# --------------------------------------------------------------------------- #
# ID lists
# --------------------------------------------------------------------------- #
def read_ids(path: Path, col: str = "id") -> list[str]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return [r[col] for r in csv.DictReader(f)]


def phase_ids(phase: str, pilot: bool) -> list[str]:
    """Ordered IDs a phase must cover. p4 uses its own sample; p3r only the rewrite targets."""
    if phase == "p4":
        return read_ids(RELABEL_DIR / "p4_sample.csv")
    ids = read_ids(RELABEL_DIR / ("pilot_list.csv" if pilot else "worklist.csv"))
    if phase == "p3r":
        rewrite = {r["id"] for r in read_rows(base_dir(pilot) / "rewrite_targets.csv") if r["action"] == "rewrite"}
        ids = [i for i in ids if i in rewrite]
    return ids


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_rows(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


# --------------------------------------------------------------------------- #
# Evidence matching
# --------------------------------------------------------------------------- #
def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def no_ws(s: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", s))


class Excerpt:
    """An excerpt prepared once for repeated evidence lookups."""

    def __init__(self, tid: str):
        self.path = SECTIONS_DIR / f"{tid}.md"
        self.text = self.path.read_text(encoding="utf-8") if self.path.exists() else ""
        self.ws = norm_ws(self.text)
        self.nows = no_ws(self.text)


def evidence_match(ev: str, ex: Excerpt, fuzzy_min: float) -> tuple[str, float]:
    """-> ('exact'|'nospace'|'fuzzy'|'fail', ratio). 'exact' = substring after whitespace collapse;
    'nospace' = substring with all whitespace removed (pdftotext splits Thai vowels with spaces);
    'fuzzy' = best window ratio >= fuzzy_min (Thai combining marks may be re-ordered)."""
    if norm_ws(ev) and norm_ws(ev) in ex.ws:
        return "exact", 1.0
    e = no_ws(ev)
    if not e:
        return "fail", 0.0
    if e in ex.nows:
        return "nospace", 1.0
    hay, n = ex.nows, len(e)
    starts: set[int] = set()
    k = 6 if n >= 12 else max(2, n // 2)
    for off in range(0, max(1, n - k + 1), max(1, k // 2)):
        gram = e[off:off + k]
        pos = hay.find(gram)
        while pos != -1 and len(starts) < 400:
            starts.add(max(0, pos - off))
            pos = hay.find(gram, pos + 1)
    best = 0.0
    for s in starts:
        for d in (-3, 0, 3):
            win = hay[max(0, s + d):max(0, s + d) + n]
            sm = SequenceMatcher(None, e, win, autojunk=False)
            if sm.real_quick_ratio() >= fuzzy_min and sm.quick_ratio() >= fuzzy_min:
                best = max(best, sm.ratio())
    return ("fuzzy", best) if best >= fuzzy_min else ("fail", best)


# --------------------------------------------------------------------------- #
# Phrase normalisation (p1 pooling)
# --------------------------------------------------------------------------- #
_KEEP_S = ("ss", "us", "is", "ics", "sis", "gas", "ous")


def _singular(w: str) -> str:
    if len(w) <= 3 or w.endswith(_KEEP_S):
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith(("ches", "shes", "xes", "sses")):
        return w[:-2]
    if w.endswith("s"):
        return w[:-1]
    return w


def normalise_phrase(p: str) -> str:
    """lowercase, trim, unify separators, singularise the head (last) word. Deterministic."""
    s = unicodedata.normalize("NFC", p).lower().strip()
    s = re.sub(r"[_/]+", " ", s)
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"[^\w\s\-+&().]", "", s)
    s = re.sub(r"\s+", " ", s).strip(" .-")
    words = s.split(" ")
    if words and words[-1]:
        words[-1] = _singular(words[-1])
    return " ".join(words)


# --------------------------------------------------------------------------- #
# Codebook
# --------------------------------------------------------------------------- #
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIELD_RE = re.compile(r"^- (label|definition|include|exclude|examples):\s*(.*)$")


def parse_codebook_file(path: Path) -> dict[str, dict]:
    """Codebook markdown: one `## <slug>` block per label with `- label:`, `- definition:`,
    `- include:`, `- exclude:`, `- examples:` lines. Text before the first `## ` is preamble."""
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


def codebook_files(d: Path) -> list[Path]:
    return [d / "topics.md", d / "methods.md", d / "raw_to_canonical.csv"]


def codebook_sha256(d: Path) -> str:
    """One hash over the three codebook files (order fixed)."""
    h = hashlib.sha256()
    for p in codebook_files(d):
        h.update(p.name.encode())
        h.update(p.read_bytes() if p.exists() else b"")
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# Note sections
# --------------------------------------------------------------------------- #
def section_spans(body: str) -> dict[str, tuple[int, int, int]]:
    """English key -> (heading_start, text_start, text_end) for the narrative sections in a note body."""
    heads = [m.start() for m in re.finditer(r"^## ", body, re.M)] + [len(body)]
    spans = {}
    for key, rx in NARRATIVE.items():
        m = rx.search(body)
        if not m:
            continue
        end = next(h for h in heads if h > m.start())
        spans[key] = (m.start(), m.end() + 1, end)
    return spans


def narrative_sections(body: str) -> dict[str, str]:
    return {k: body[a:b].strip() for k, (_, a, b) in section_spans(body).items()}


def excerpt_abstract(ex_text: str) -> str:
    m = re.search(r"^## English Abstract\s*$(.*?)(?=^## |\Z)", ex_text, re.M | re.S)
    return m.group(1).strip() if m else ""


# --------------------------------------------------------------------------- #
# Manifest
# --------------------------------------------------------------------------- #
def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {}


def save_manifest(m: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def script_hashes() -> dict:
    return {p.name: sha256_file(p)[:16] for p in sorted((REPO_ROOT / "ops" / "scripts").glob("relabel_*.py"))}


def prompt_hashes(phase: str) -> dict:
    tmpl, schema = PHASE_FILES[phase]
    if relabel_cfg().get("engine") == "codex":  # codex runs use prompts/codex/<template> + a strict schema
        return {f"codex/{tmpl}": sha256_file(PROMPTS_DIR / "codex" / tmpl),
                f"codex/{schema}": sha256_file(PROMPTS_DIR / "codex" / schema) if schema else "",
                "relabel_codex_run.py": sha256_file(REPO_ROOT / "ops" / "scripts" / "relabel_codex_run.py")}
    out = {tmpl: sha256_file(PROMPTS_DIR / tmpl)}
    if schema:
        out[schema] = sha256_file(PROMPTS_DIR / schema)
    out["RUNBOOK.md"] = sha256_file(PROMPTS_DIR / "RUNBOOK.md")
    agent = f"relabel-{'p3' if phase == 'p4' else phase}.md"  # lean worker built by relabel_agents.py
    out[agent] = sha256_file(REPO_ROOT / ".claude" / "agents" / agent)
    return out


def ascii(s) -> str:
    return str(s).encode("ascii", "replace").decode()

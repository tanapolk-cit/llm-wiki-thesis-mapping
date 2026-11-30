#!/usr/bin/env python3
"""common.py - shared helpers for the vault scripts (stdlib only).

Provides:
  - load_config(): a minimal YAML-subset reader for ops/config.yaml (no PyYAML dependency).
  - parse_note(path): read a thesis/label Markdown note -> (frontmatter dict, wikilinks, body).
  - iter_theses(wiki_dir): yield parsed thesis notes.
  - slugify(), thesis_id_from_filename().

The config reader supports exactly the constructs used in ops/config.yaml:
block maps, block sequences of inline flow maps (`- {a: 1}`), inline flow lists (`[1, 2]`),
scalars (int/float/bool/str, optionally quoted), and `#` comments. It is intentionally small;
if you add exotic YAML to the config, install PyYAML instead.
"""
from __future__ import annotations
import re
import sys
import unicodedata
from pathlib import Path

# Emit valid UTF-8 on stdout/stderr. On Windows/mingw the default console code page
# (cp874/cp1252) mangles Thai into garbled bytes that pollute output; force UTF-8 so any
# accidental Thai print stays correct. Scripts still prefer ASCII summaries over raw text.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:  # noqa: BLE001
        pass

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "ops" / "config.yaml"
WIKI_DIR = REPO_ROOT / "wiki"

WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


# --------------------------------------------------------------------------- #
# Minimal YAML-subset config reader
# --------------------------------------------------------------------------- #
def _coerce(val: str):
    v = val.strip()
    if v == "" or v == "~" or v.lower() == "null":
        return None
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    if (v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'"):
        return v[1:-1]
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        pass
    return v


def _parse_flow(s: str):
    """Parse an inline flow collection: [a, b] or {k: v, k2: v2}."""
    s = s.strip()
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        return [_coerce(x) for x in _split_commas(inner)] if inner else []
    if s.startswith("{") and s.endswith("}"):
        inner = s[1:-1].strip()
        d = {}
        for part in _split_commas(inner):
            if ":" in part:
                k, val = part.split(":", 1)
                d[k.strip()] = _coerce(val)
        return d
    return _coerce(s)


def _split_commas(s: str):
    """Split on commas not nested in brackets/braces."""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return out


def _strip_comment(line: str) -> str:
    # remove trailing # comment when not inside quotes (config has no '#' inside quotes)
    in_s = False
    quote = ""
    for i, ch in enumerate(line):
        if ch in "\"'":
            if not in_s:
                in_s, quote = True, ch
            elif ch == quote:
                in_s = False
        elif ch == "#" and not in_s:
            return line[:i]
    return line


def _parse_block(lines, idx, indent):
    """Recursively parse a block at a given indentation. Returns (node, next_idx)."""
    # Decide list vs map by first meaningful line at this indent.
    node = None
    i = idx
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if stripped == "":
            i += 1
            continue
        cur_indent = len(raw) - len(raw.lstrip(" "))
        if cur_indent < indent:
            break
        if cur_indent > indent:  # shouldn't happen at this level
            i += 1
            continue

        if stripped.startswith("- "):
            if node is None:
                node = []
            item = stripped[2:].strip()
            node.append(_parse_flow(item))
            i += 1
        else:
            if node is None:
                node = {}
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip()
            if val == "":
                # nested block follows
                child, i = _parse_block(lines, i + 1, indent + 2)
                node[key] = child if child is not None else {}
            else:
                node[key] = _parse_flow(val)
                i += 1
    return node, i


def load_config(path: Path = CONFIG_PATH) -> dict:
    lines = [_strip_comment(l).rstrip() for l in path.read_text(encoding="utf-8").splitlines()]
    node, _ = _parse_block(lines, 0, 0)
    return node or {}


# --------------------------------------------------------------------------- #
# Note parsing
# --------------------------------------------------------------------------- #
def parse_note(path: Path):
    """Return (frontmatter: dict, links: list[str], body: str)."""
    text = path.read_text(encoding="utf-8").lstrip("﻿").lstrip()
    fm: dict = {}
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            fm_block = text[3:end].strip("\n")
            body = text[end + 4:]
            fm, _ = _parse_block([_strip_comment(l).rstrip() for l in fm_block.splitlines()], 0, 0)
            fm = fm or {}
    links = [m.split("|", 1)[0].split("#", 1)[0].strip() for m in WIKILINK_RE.findall(text)]
    return fm, links, body


def iter_theses(wiki_dir: Path = WIKI_DIR):
    tdir = wiki_dir / "theses"
    if not tdir.is_dir():
        return
    for p in sorted(tdir.glob("*.md")):
        fm, links, body = parse_note(p)
        yield p, fm, links, body


def thesis_stems(wiki_dir: Path = WIKI_DIR) -> dict:
    """id -> note filename stem. Links must target the stem, not the bare id: Obsidian resolves
    [[t1005]] to the file raw/sections/t1005.md (filename match beats alias match)."""
    return {str(fm.get("id")): p.stem for p, fm, _, _ in iter_theses(wiki_dir) if fm.get("id")}


def thesis_link(tid: str, stems: dict) -> str:
    stem = stems.get(tid)
    return f"[[{stem}|{tid}]]" if stem else f"[[{tid}]]"


def slugify(label: str) -> str:
    s = unicodedata.normalize("NFC", label).strip().lower()
    s = re.sub(r"[^\w฀-๿]+", "-", s, flags=re.UNICODE)
    return s.strip("-")


def thesis_id_from_filename(name: str) -> str:
    m = re.match(r"(\d+)_", name)
    return f"t{m.group(1)}" if m else ""


# --------------------------------------------------------------------------- #
# Thai text repair (legacy PDF font encodings; found 2026-10-30, see wiki/log.md)
# --------------------------------------------------------------------------- #
# 1. Microsoft "Thai PUA" glyph variants (shifted tone marks / vowels) -> standard code points.
THAI_PUA = {0xF700: 0x0E10, 0xF701: 0x0E34, 0xF702: 0x0E35, 0xF703: 0x0E36, 0xF704: 0x0E37, 0xF705: 0x0E48,
            0xF706: 0x0E49, 0xF707: 0x0E4A, 0xF708: 0x0E4B, 0xF709: 0x0E4C, 0xF70A: 0x0E48, 0xF70B: 0x0E49,
            0xF70C: 0x0E4A, 0xF70D: 0x0E4B, 0xF70E: 0x0E4C, 0xF70F: 0x0E0D, 0xF710: 0x0E31, 0xF711: 0x0E4D,
            0xF712: 0x0E47, 0xF713: 0x0E48, 0xF714: 0x0E49, 0xF715: 0x0E4A, 0xF716: 0x0E4B, 0xF717: 0x0E4C,
            0xF718: 0x0E38, 0xF719: 0x0E39, 0xF71A: 0x0E3A}
# 2. Latin-1 stand-ins inside Thai words (mapping inferred from corpus contexts: ที่, ขั้น, ปลั๊ก, เดี๋ยว, ศักดิ์;
#    the three consonants occur in one file only: ภาควิชา, การศึกษา, หลักสูตร).
THAI_LATIN = {"É": "\u0E48", "Ê": "\u0E49", "Ë": "\u0E4A", "Ì": "\u0E4B", "Í": "\u0E4C",
              "ü": "\u0E27", "ý": "\u0E28", "ÿ": "\u0E2A"}
_THAI = "\u0E01-\u0E4F"
# 3. Some fonts emit a tone mark as an arbitrary byte that differs between font subsets of one file (control
#    characters, '$', 'A', '(' ...). Only the control characters can be removed safely (they never occur in text);
#    the mark is then missing, which reads better than a stray byte. Printable stand-ins stay as they are.
_CTRL_IN_THAI = re.compile(rf"(?<=[{_THAI}])[\x01-\x08\x0b\x0c\x0e-\x1f]+(?=[\s{_THAI}]|$)", re.M)


def normalise_thai(text: str) -> tuple[str, dict]:
    """Repair legacy Thai PDF encodings deterministically -> (text, counts of each repair).
    Leaves already-correct Thai unchanged. Never prints."""
    rep = {}
    n = sum(1 for c in text if 0xF700 <= ord(c) <= 0xF71A)
    if n:
        text = text.translate(THAI_PUA)
        rep["pua"] = n
    pat = re.compile(rf"(?<=[{_THAI}])[{''.join(THAI_LATIN)}]")
    text, n = pat.subn(lambda m: THAI_LATIN[m.group(0)], text)
    if n:
        rep["latin"] = n
    text, n = _CTRL_IN_THAI.subn("", text)
    if n:
        rep["control"] = n
    # 4. sara am written as nikhahit + aa, or split by a space ("ก าลัง"; no Thai word starts with aa)
    text, n1 = re.subn("\u0E4D\u0E32", "\u0E33", text)
    text, n2 = re.subn(r"(?<=[\u0E01-\u0E2E])((?:[\u0E48-\u0E4B])?) \u0E32", "\\1\u0E33", text)
    if n1 + n2:
        rep["sara_am"] = n1 + n2
    return text, rep


if __name__ == "__main__":
    cfg = load_config()
    import json
    print(json.dumps(cfg, ensure_ascii=False, indent=2))

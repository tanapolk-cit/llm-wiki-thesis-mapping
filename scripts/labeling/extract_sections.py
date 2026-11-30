#!/usr/bin/env python3
"""extract_sections.py - slice each thesis sidecar into a small evidence excerpt (token saver).

Workers otherwise read the whole sidecar (up to ~140k chars). This detects the Thai chapter structure
(บทที่ 1/3/4/5) in the clean PyMuPDF text and writes a bounded excerpt per thesis to raw/sections/<id>.md:
English Abstract + Objective (ch.1) + Methodology (ch.3) + Results (ch.4) + Conclusion (ch.5), each capped.
Workers read this instead of the full sidecar -> ~5-10x fewer input tokens and better focus.

Fallback: if chapters can't be located, emit the abstract + a bounded body slice and flag low-confidence.
ASCII-only stdout (never prints Thai).

Usage: python ops/scripts/extract_sections.py [--ids t1,t2] [--limit N]
"""
from __future__ import annotations
import argparse
import re
from pathlib import Path

from common import REPO_ROOT, normalise_thai

TXT = REPO_ROOT / "raw" / "text"
OUT = REPO_ROOT / "raw" / "sections"
# "บทที่ N"; the tone mark may be missing or replaced by one stray byte in legacy-font PDFs (2026-10-30 repair)
CH = re.compile(r"^\s*บทที(?:่|[^\s\d฀-๿])?\s*([๑๒๓๔๕1-5])", re.M)
THAI_DIGIT = {"๑": 1, "๒": 2, "๓": 3, "๔": 4, "๕": 5}
REFS = re.compile(r"(บรรณานุกรม|ภาคผนวก|เอกสารอ้างอิง|References)")
OBJ = re.compile(r"วัตถุประสงค์")
CAPS = {"objective": 1600, "method": 4000, "results": 4000, "conclusion": 3000}


def english_abstract(t: str) -> str:
    m = re.search(r"\bAbstract\b", t)
    if not m:
        return ""
    seg = t[m.end():]
    stop = re.search(r"(บทที่|Chapter\b|สารบัญ|Acknowled|กิตติกรรม|Keywords?:)", seg)
    if stop:
        seg = seg[:stop.start()]
    return re.sub(r"\n{2,}", "\n", seg).strip()[:1400]


def body_chapter_starts(t: str) -> dict:
    pos = {}
    for m in CH.finditer(t):
        d = m.group(1)
        n = THAI_DIGIT.get(d) or (int(d) if d.isdigit() else None)
        if n:
            pos.setdefault(n, []).append(m.start())
    # body start = last occurrence (TOC entries come earlier)
    return {n: v[-1] for n, v in pos.items()}


def clip(s: str, n: int) -> str:
    s = re.sub(r"\n{3,}", "\n\n", s).strip()
    return s[:n]


def build(tid: str) -> tuple[str, bool]:
    p = TXT / f"{tid}.txt"
    if not p.exists():
        return "", False
    return build_from_text(tid, p.read_text(encoding="utf-8", errors="replace"))


def build_from_text(tid: str, raw: str) -> tuple[str, bool]:
    t, _ = normalise_thai(raw)
    starts = body_chapter_starts(t)
    ordered = sorted(starts.items(), key=lambda kv: kv[1])  # (chap, pos) by position
    span = {}
    for idx, (n, s) in enumerate(ordered):
        e = ordered[idx + 1][1] if idx + 1 < len(ordered) else len(t)
        span[n] = (s, e)
    ok = all(n in span for n in (3, 4, 5))  # need method/results/conclusion

    parts = [f"# Section excerpts for {tid} (auto-extracted evidence; summarize FROM this)"]
    abs_ = english_abstract(t)
    if abs_:
        parts += ["\n## English Abstract\n", abs_]
    # objective from ch.1
    if 1 in span:
        c1 = t[span[1][0]:span[1][1]]
        om = OBJ.search(c1)
        obj = c1[om.start():] if om else c1
        parts += ["\n## Objective / scope (ch.1)\n", clip(obj, CAPS["objective"])]
    for n, name in ((3, "Methodology (ch.3)"), (4, "Results (ch.4)"), (5, "Conclusion (ch.5)")):
        if n in span:
            seg = t[span[n][0]:span[n][1]]
            r = REFS.search(seg)                 # trim trailing references/appendix
            if r and r.start() > 500:
                seg = seg[:r.start()]
            key = "method" if n == 3 else ("results" if n == 4 else "conclusion")
            parts += [f"\n## {name}\n", clip(seg, CAPS[key])]
    if not ok:
        # fallback: bounded body slice
        body = t[int(len(t) * 0.08): int(len(t) * 0.85)]
        parts += ["\n## (chapters not fully detected — bounded body slice; verify against raw/text/)\n",
                  clip(body, 12000)]
    return "\n".join(parts) + "\n", ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    ids = [p.stem for p in sorted(TXT.glob("*.txt"))]
    if args.ids:
        want = set(args.ids.split(",")); ids = [i for i in ids if i in want]
    if args.limit:
        ids = ids[: args.limit]

    full_chars = exc_chars = ok_count = 0
    for tid in ids:
        content, ok = build(tid)
        if not content:
            continue
        (OUT / f"{tid}.md").write_text(content, encoding="utf-8")
        full_chars += (TXT / f"{tid}.txt").stat().st_size
        exc_chars += len(content.encode("utf-8"))
        ok_count += ok
    n = len(ids)
    ratio = (full_chars / exc_chars) if exc_chars else 0
    print(f"wrote {n} excerpts to raw/sections/ (chapters detected: {ok_count}/{n})")
    print(f"  total bytes: full={full_chars:,} excerpt={exc_chars:,}  ->  {ratio:.1f}x smaller")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

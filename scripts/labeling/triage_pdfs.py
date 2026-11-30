#!/usr/bin/env python3
"""triage_pdfs.py - classify each source PDF by extraction feasibility.

For every PDF in the corpus dir, records the PDF producer and the Thai-glyph density of a
sample text extraction, then assigns a controlled status:

    text_ok      Thai extracts and is dense/clean enough for structured extraction
    text_noisy   Thai extracts but is sparse/degraded (reordered marks, U+FFFD)
    ocr_needed   (near) no Thai text extracted (e.g. Word PDFs w/o ToUnicode map)

Output: a manifest CSV (default ops/triage_manifest.csv) driving OCR routing.
This is deterministic and touches no source files. Requires `pdftotext` + `pdfinfo` on PATH.

Usage:
    python ops/scripts/triage_pdfs.py [--corpus DIR] [--out CSV] [--sample-pages N]
"""
from __future__ import annotations
import argparse
import csv
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

THAI_RE = re.compile(r"[฀-๿]")
REPLACEMENT_RE = re.compile(r"�")

# Thresholds (tunable). Density = thai chars per sampled page.
OCR_NEEDED_MAX_THAI = 20        # <= this many Thai chars total across sample -> ocr_needed
NOISY_DENSITY = 40             # < this many Thai chars/page (but > ocr threshold) -> text_noisy
NOISY_REPLACEMENT_RATIO = 0.02  # >= this share of U+FFFD among thai-ish content -> text_noisy


def run(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=120).stdout or ""
    except Exception as e:  # noqa: BLE001
        return f"__ERROR__:{e}"


def pdf_producer(pdf: Path) -> str:
    out = run(["pdfinfo", str(pdf)])
    for line in out.splitlines():
        if line.lower().startswith("producer:"):
            return line.split(":", 1)[1].strip()
    return ""


def sample_text(pdf: Path, pages: int) -> str:
    return run(["pdftotext", "-enc", "UTF-8", "-f", "1", "-l", str(pages), str(pdf), "-"])


def classify(thai_total: int, pages: int, replacement: int) -> str:
    if thai_total <= OCR_NEEDED_MAX_THAI:
        return "ocr_needed"
    density = thai_total / max(pages, 1)
    repl_ratio = replacement / max(thai_total, 1)
    if density < NOISY_DENSITY or repl_ratio >= NOISY_REPLACEMENT_RATIO:
        return "text_noisy"
    return "text_ok"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="raw_theses/raw_theses")
    ap.add_argument("--out", default="ops/triage_manifest.csv")
    ap.add_argument("--sample-pages", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0, help="process only first N (0 = all)")
    args = ap.parse_args()

    corpus = Path(args.corpus)
    if not corpus.is_dir():
        print(f"corpus dir not found: {corpus}", file=sys.stderr)
        return 1

    pdfs = sorted(corpus.glob("*.pdf"))
    if args.limit:
        pdfs = pdfs[: args.limit]
    if not pdfs:
        print("no PDFs found", file=sys.stderr)
        return 1

    rows = []
    counts = {"text_ok": 0, "text_noisy": 0, "ocr_needed": 0}
    for i, pdf in enumerate(pdfs, 1):
        name = pdf.name
        nfc_ok = unicodedata.is_normalized("NFC", name)
        # thesis id from leading numeric prefix "1004_..." -> "t1004"
        m = re.match(r"(\d+)_", name)
        tid = f"t{m.group(1)}" if m else ""
        # two different theses can share a prefix (1332, 1333, 141): in filename order the first keeps the id,
        # the next get b, c, ... (before 2026-10-30 they collided and one PDF's text overwrote the other's)
        seen = {r["id"] for r in rows}
        base, k = tid, 0
        while tid and tid in seen:
            k += 1
            tid = base + "bcdefgh"[k - 1]
        producer = pdf_producer(pdf)
        text = sample_text(pdf, args.sample_pages)
        thai_total = len(THAI_RE.findall(text))
        replacement = len(REPLACEMENT_RE.findall(text))
        status = classify(thai_total, args.sample_pages, replacement)
        counts[status] += 1
        rows.append({
            "id": tid,
            "filename": name,
            "producer": producer,
            "thai_chars_sampled": thai_total,
            "replacement_chars": replacement,
            "nfc_ok": nfc_ok,
            "status": status,
        })
        if i % 50 == 0:
            print(f"  ...{i}/{len(pdfs)}", file=sys.stderr)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows -> {out}")
    print(f"  text_ok={counts['text_ok']}  text_noisy={counts['text_noisy']}  ocr_needed={counts['ocr_needed']}")
    non_nfc = sum(1 for r in rows if not r["nfc_ok"])
    if non_nfc:
        print(f"  WARNING: {non_nfc} filenames are not NFC-normalized")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

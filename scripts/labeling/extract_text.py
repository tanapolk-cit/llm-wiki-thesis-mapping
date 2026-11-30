#!/usr/bin/env python3
"""extract_text.py - produce text sidecars for each thesis PDF (Layer 1 evidence).

Reads the triage manifest (ops/triage_manifest.csv). For each PDF:
  - text_ok / text_noisy -> pdftotext -> raw/text/<id>.txt
  - ocr_needed           -> pdftoppm + OCR -> raw/ocr/<id>.txt  (needs Tesseract or EasyOCR)

Sidecars let future reviewers inspect evidence without reprocessing PDFs. Idempotent:
skips files whose sidecar already exists unless --force. Uses Python file APIs only
(bash mishandles the long Thai filenames).

Usage:
    python ops/scripts/extract_text.py [--manifest CSV] [--only STATUS] [--force] [--limit N]
"""
from __future__ import annotations
import argparse
import csv
import subprocess
import sys
from pathlib import Path

from common import REPO_ROOT, load_config


def run(cmd: list[str], timeout: int = 180) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "")
    except Exception as e:  # noqa: BLE001
        return 1, f"__ERROR__:{e}"


def pdftotext(pdf: Path) -> str:
    _, out = run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"])
    return out


def pymupdf_text(pdf: Path) -> str:
    """Primary extractor: PyMuPDF orders Thai combining marks correctly (unlike pdftotext)."""
    try:
        import fitz  # PyMuPDF
    except Exception:
        return ""
    try:
        doc = fitz.open(str(pdf))
        return "\n".join(page.get_text() for page in doc)
    except Exception as e:  # noqa: BLE001
        return f"__ERROR__:{e}"


def extract_digital(pdf: Path) -> str:
    """Prefer PyMuPDF (correct Thai ordering); fall back to pdftotext if unavailable/empty."""
    out = pymupdf_text(pdf)
    if out and not out.startswith("__ERROR__") and out.strip():
        return out
    return pdftotext(pdf)


def ocr(pdf: Path, workdir: Path) -> str:
    """Render pages then OCR. Prefers Tesseract (tha+eng); falls back to EasyOCR if present."""
    workdir.mkdir(parents=True, exist_ok=True)
    prefix = workdir / "page"
    rc, _ = run(["pdftoppm", "-r", "300", "-png", str(pdf), str(prefix)], timeout=600)
    imgs = sorted(workdir.glob("page*.png"))
    if not imgs:
        return "__ERROR__: pdftoppm produced no images"
    # Tesseract path
    if run(["tesseract", "--version"])[0] == 0:
        texts = []
        for img in imgs:
            rc, out = run(["tesseract", str(img), "-", "-l", "tha+eng"], timeout=300)
            texts.append(out)
        return "\n".join(texts)
    # EasyOCR fallback
    try:
        import easyocr  # type: ignore
        reader = easyocr.Reader(["th", "en"], gpu=False)
        return "\n".join("\n".join(reader.readtext(str(img), detail=0)) for img in imgs)
    except Exception:  # noqa: BLE001
        return "__ERROR__: no OCR engine (install Tesseract+tha or `pip install easyocr`)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="ops/triage_manifest.csv")
    ap.add_argument("--only", choices=["text_ok", "text_noisy", "ocr_needed"], default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    cfg = load_config()
    corpus = REPO_ROOT / cfg["corpus_dir"]
    manifest = REPO_ROOT / args.manifest
    if not manifest.is_file():
        print(f"manifest not found: {manifest} (run triage_pdfs.py first)", file=sys.stderr)
        return 1

    rows = list(csv.DictReader(manifest.open(encoding="utf-8")))
    if args.only:
        rows = [r for r in rows if r["status"] == args.only]
    if args.limit:
        rows = rows[: args.limit]

    text_dir = REPO_ROOT / "raw" / "text"
    ocr_dir = REPO_ROOT / "raw" / "ocr"
    text_dir.mkdir(parents=True, exist_ok=True)
    ocr_dir.mkdir(parents=True, exist_ok=True)

    done = skipped = errors = 0
    for i, r in enumerate(rows, 1):
        tid, fname, status = r["id"], r["filename"], r["status"]
        pdf = corpus / fname
        if status == "ocr_needed":
            out_path = ocr_dir / f"{tid}.txt"
        else:
            out_path = text_dir / f"{tid}.txt"
        if out_path.exists() and not args.force:
            skipped += 1
            continue
        if not pdf.is_file():
            print(f"  MISSING pdf: {fname}", file=sys.stderr)
            errors += 1
            continue
        if status == "ocr_needed":
            content = ocr(pdf, REPO_ROOT / "raw" / "_ocr_work" / tid)
        else:
            content = extract_digital(pdf)
        if content.startswith("__ERROR__"):
            print(f"  {tid}: {content}", file=sys.stderr)
            errors += 1
            continue
        out_path.write_text(content, encoding="utf-8")
        done += 1
        if i % 50 == 0:
            print(f"  ...{i}/{len(rows)}", file=sys.stderr)

    print(f"extracted={done} skipped={skipped} errors={errors}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

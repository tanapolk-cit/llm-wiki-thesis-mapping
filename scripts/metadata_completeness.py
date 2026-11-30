"""Metadata completeness of the in-scope thesis notes (paper revision, Reviewer 2: "rate of fields that could not
be extracted"). Read-only over wiki/theses/*.md frontmatter; prints ASCII counts only (no Thai to the console) and
writes paper/revision/numbers_revision.md (section N4).

A field counts as missing when it is absent, empty, an empty list, null, or the not-extracted placeholder.
"""
from __future__ import annotations

import datetime as dt
import pathlib

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data_io import OUT as _RO, iter_theses  # noqa: E402  released data/theses.csv

ROOT = pathlib.Path(__file__).resolve().parents[2]
THESES = ROOT / "wiki" / "theses"
OUT = _RO / "numbers_revision_N4.md"
PLACEHOLDER = "ยังไม่ได้สกัดข้อมูลอย่างมั่นใจ"
FIELDS = ["title_th", "title_en", "authors", "advisors", "year_be", "year_ce", "academic_year_be", "faculty",
          "department", "program", "keywords", "source_pdf", "source_text"]


def missing(v) -> bool:
    if v is None:
        return True
    if isinstance(v, str):
        return not v.strip() or PLACEHOLDER in v
    if isinstance(v, (list, tuple, dict)):
        return len(v) == 0 or all(missing(x) for x in (v.values() if isinstance(v, dict) else v))
    return False


def main() -> None:
    notes = [fm for _p, fm, _l, _b in iter_theses() if fm]
    n = len(notes)
    cv = sorted({str(x.get("corpus_version")) for x in notes})
    rows = [(f, sum(missing(x.get(f)) for x in notes)) for f in FIELDS]
    inferred = sum(1 for x in notes if str(x.get("academic_year_inferred")).lower() == "true")
    status: dict[str, int] = {}
    for x in notes:
        status[str(x.get("extraction_status"))] = status.get(str(x.get("extraction_status")), 0) + 1
    any_core = sum(1 for x in notes if any(missing(x.get(f)) for f in ("authors", "advisors", "title_en", "keywords")))

    lines = [f"## N4 - metadata completeness (generated {dt.datetime.now().astimezone().isoformat(timespec='seconds')} "
             f"by ops/scripts/metadata_completeness.py; corpus_version {', '.join(cv)}; N = {n})", "",
             "| field | missing | % |", "|---|---:|---:|"]
    lines += [f"| {f} | {k} | {100 * k / n:.1f} |" for f, k in rows]
    lines += ["", f"- academic year inferred (not printed on title page): {inferred} ({100 * inferred / n:.1f}%)",
              f"- extraction_status: {status}",
              f"- notes missing at least one of authors/advisors/title_en/keywords: {any_core} ({100 * any_core / n:.1f}%)",
              ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"notes {n}")
    for f, k in rows:
        print(f"{f:18s} missing {k:4d} ({100 * k / n:.1f}%)")
    print(f"inferred_year {inferred}  status {status}  any_core_missing {any_core}")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

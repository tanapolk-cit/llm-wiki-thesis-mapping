"""Released copy of ops/scripts/score_expert_review.py: the scoring functions (wilson, kappa_ac1, pct, score)
are verbatim. The vault version read the expert's ticks from the annotated PDF booklet (not released: it
holds thesis excerpts); this copy reads the same marks from reliability/expert_review/. ASCII-only stdout.
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter, defaultdict

from data_io import OUT, REPO_ROOT

ROOT = REPO_ROOT
ANN = ROOT / "paper" / "revision" / "expert_review_booklet_ann.pdf"  # name only (not released)
EXP = ROOT / "reliability" / "expert_review"
KEY = EXP / "key_v2.csv"
MARKS = EXP / "expert_review_marks.csv"
DRAFT = EXP / "draft_judgments.csv"
REPORT = OUT / "expert_review_scores.md"


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def kappa_ac1(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    k = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    q = (pa + pb) / 2
    pe2 = 2 * q * (1 - q)
    ac1 = (po - pe2) / (1 - pe2) if pe2 < 1 else float("nan")
    return po, k, ac1


def pct(k, n):
    p, lo, hi = wilson(k, n)
    return f"{k}/{n} = {100 * p:.0f}% (95% CI {100 * lo:.0f}-{100 * hi:.0f})"


def score(rows):
    key = defaultdict(set)
    for r in csv.DictReader(open(KEY, encoding="utf-8")):
        if r["dimension"] == "triz" and r["label"] != "none":
            m = re.match(r"\D*0*(\d+)", r["label"])
            if m:
                key[r["id"]].add(int(m.group(1)))
    out = ["# Expert review of the AI-drafted validation: scores", "",
           f"Source: `{ANN.relative_to(ROOT).as_posix()}`, read by `ops/scripts/score_expert_review.py`. "
           "Per-item marks: `ops/validation/expert_review_marks.csv`.", ""]

    def rates(part):
        rs = [r for r in rows if r["part"] == part]
        c = Counter(r["decision"] for r in rs)
        return rs, c

    # Part A
    rs, c = rates("A")
    out += ["## Part A: TRIZ (40 theses)", "",
            f"Expert decisions on the AI draft: adopt {c['adopt']}, revise {c['revise']}, blank {c['blank']}, "
            f"both ticked {c['both']}.", ""]
    final, notes = [], []
    for r in rs:
        it, t = r["item"], r["ticked"]
        app = "yes" if "yes" in t and "no" not in t else "no" if "no" in t and "yes" not in t else None
        typed = " ".join(v for k, v in r["text"] if k == "numbers):")
        nums = {int(x) for x in re.findall(r"\d+", typed)}
        conf = next((x for x in ("1", "2", "3") if x in t), "")
        if r["decision"] == "adopt":
            f_app, f_pr = it["app"], set(it["princ"])
            if nums and nums != it["princ"]:
                notes.append(f"{it['id']}: ticked Adopt but wrote principles {sorted(nums)} "
                             f"(draft {sorted(it['princ'])}); typed numbers used")
                f_pr = nums
            if app and app != it["app"]:
                notes.append(f"{it['id']}: ticked Adopt but TRIZ applicable {app} (draft {it['app']}); tick used")
                f_app = app
        else:
            f_app = app or it["app"]
            f_pr = nums if nums else (set() if f_app == "no" else set(it["princ"]))
        if f_app == "no":
            f_pr = set()
        final.append({"id": it["id"], "app": f_app, "princ": f_pr, "conf": conf, "draft": it,
                      "changed": (f_app != it["app"]) or (f_pr != it["princ"])})
    changed = sum(f["changed"] for f in final)
    out += [f"Answers that differ from the draft after reading the marks (applicability or principle set): "
            f"{pct(changed, len(final))}.", ""]
    pairs = [(int(f["app"] == "yes"), int(bool(key.get(f["id"])))) for f in final]
    po, k, ac1 = kappa_ac1(pairs)
    ey, my = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    both = [(f["princ"], key[f["id"]]) for f in final if f["app"] == "yes" and f["princ"] and key.get(f["id"])]
    tp = sum(len(a & b) for a, b in both)
    ne = sum(len(a) for a, _ in both)
    nm = sum(len(b) for _, b in both)
    jac = sum(len(a & b) / len(a | b) for a, b in both) / max(len(both), 1)
    anyo = sum(bool(a & b) for a, b in both)
    prec, rec = tp / max(nm, 1), tp / max(ne, 1)
    f1 = 2 * prec * rec / max(prec + rec, 1e-9)
    out += ["| Expert vs model | Result |", "|---|---|",
            f"| TRIZ applicable: agreement | {pct(round(po * len(pairs)), len(pairs))} |",
            f"| TRIZ applicable: Cohen kappa / Gwet AC1 | {k:.2f} / {ac1:.2f} |",
            f"| Expert yes / model yes | {ey} / {my} |",
            f"| Both yes: at least one shared principle | {pct(anyo, len(both))} |",
            f"| Both yes: mean principle Jaccard | {jac:.2f} |",
            f"| Principles, micro precision / recall / F1 (model vs expert) | {prec:.2f} / {rec:.2f} / {f1:.2f} |",
            ""]
    cc = Counter(f["conf"] or "blank" for f in final)
    out += [f"Expert confidence ticks: 1 = {cc['1']}, 2 = {cc['2']}, 3 = {cc['3']}, blank = {cc['blank']}.", ""]
    if notes:
        out += ["Marks needing a check:", ""] + [f"- {n}" for n in notes] + [""]

    # Part B
    rs, c = rates("B")
    out += ["## Part B: topic and method labels (167)", "",
            f"Expert decisions on the AI draft verdicts: adopt {c['adopt']}, revise {c['revise']}, blank {c['blank']},"
            f" both ticked {c['both']}.", ""]
    res = defaultdict(lambda: [0, 0])
    flips = []
    for r in rs:
        it, t = r["item"], r["ticked"]
        v = it["verdict"]
        if r["decision"] == "revise":
            if "correct" in t and "incorrect," not in t:
                v = "correct"
            elif any(x.startswith("incorrect") for x in t):
                v = "incorrect"
        if v != it["verdict"]:
            flips.append(f"{it['id']} {it['dim']} {it['label']}: draft {it['verdict']} -> expert {v}")
        res[it["dim"]][0] += v == "correct"
        res[it["dim"]][1] += 1
    tk = res["topic"][0] + res["method"][0]
    tn = res["topic"][1] + res["method"][1]
    out += ["| Model labels judged correct by the expert | Result |", "|---|---|",
            f"| Topics | {pct(*res['topic'])} |", f"| Methods | {pct(*res['method'])} |", f"| All | {pct(tk, tn)} |",
            ""]
    if flips:
        out += ["Verdicts the expert changed:", ""] + [f"- {x}" for x in flips] + [""]
    rs, c = rates("BM")
    out += [f"Missing-label blocks (40): adopt {c['adopt']}, revise {c['revise']}, blank {c['blank']}.", ""]
    for r in rs:
        if r["text"]:
            out.append(f"- {r['item']['id']}: " + "; ".join(f"{a} {b}" for a, b in r["text"]))
    out.append("")

    # Codebook
    rs, c = rates("C")
    out += ["## Codebook audit (75 labels)", "",
            f"Expert decisions on the AI draft: adopt {c['adopt']}, revise {c['revise']}, blank {c['blank']}, "
            f"both ticked {c['both']}.", ""]
    fin = Counter()
    for r in rs:
        t = r["ticked"]
        d = r["item"]["decision"]
        if r["decision"] == "revise":
            for opt in ("keep", "reword", "rename", "merge", "split", "unclear"):
                if opt in t:
                    d = opt
            if d != r["item"]["decision"]:
                out.append(f"- {r['item']['slug']}: draft {r['item']['decision']} -> expert {d}")
        fin[{"reword definition/rules": "reword"}.get(d, d)] += 1
    out += ["", "Final decisions: " + ", ".join(f"{k} {v}" for k, v in fin.most_common()), ""]
    rs, c = rates("CM")
    out += ["Proposed missing labels: " + ", ".join(f"{r['item']['label']}: {r['decision']}"
                                                   + (f" ({'|'.join(r['ticked'])})" if r["ticked"] else "")
                                                   for r in rs), ""]
    allr = [r for r in rows]
    ca = Counter(r["decision"] for r in allr)
    out += ["## Overall", "", f"All {len(allr)} decision points: adopt {ca['adopt']}, revise {ca['revise']}, "
            f"blank {ca['blank']}, both {ca['both']}. Revision rate {pct(ca['revise'], len(allr))}.", ""]
    typed = [(r["part"], r["item"].get("id", r["item"].get("slug", r["item"].get("label"))), a, b)
             for r in allr for a, b in r["text"]]
    out += ["## All typed entries", ""] + [f"- {p} {i}: {a} {b}" for p, i, a, b in typed] + [""]
    REPORT.write_text("\n".join(out), encoding="utf-8")
    print("partA", Counter(r["decision"] for r in rows if r["part"] == "A"), "changed", changed,
          f"app agree {po:.2f} kappa {k:.2f} ac1 {ac1:.2f} anyoverlap {anyo}/{len(both)} jac {jac:.2f}")
    print("partB", dict(res), "flips", len(flips))
    print("codebook", Counter(r["decision"] for r in rows if r["part"] == "C"), "typed entries", len(typed))


def load_rows() -> list[dict]:
    """Released loader (new): rebuild the rows that main() read from the annotated booklet, from
    expert_review_marks.csv (the expert's ticks and typed text, one row per decision point, booklet order) and
    draft_judgments.csv (the AI draft shown to the expert, same order)."""
    marks = list(csv.DictReader(open(MARKS, encoding="utf-8")))
    draft = list(csv.DictReader(open(DRAFT, encoding="utf-8")))
    assert len(marks) == len(draft), (len(marks), len(draft))
    rows = []
    for m, d in zip(marks, draft):
        assert m["part"] == d["part"] and m["id"] == d["id"], (m["part"], m["id"], d["part"], d["id"])
        p = d["part"]
        if p == "A":
            item = {"id": d["id"], "app": d["draft_triz_applicable"],
                    "princ": {int(x) for x in d["draft_principles"].split()}}
        elif p == "B":
            item = {"id": d["id"], "dim": d["dim_or_sheet"], "label": d["label_or_slug"],
                    "verdict": d["draft_verdict"], "err": d["draft_error_type"]}
        elif p == "BM":
            item = {"id": d["id"]}
        elif p == "C":
            item = {"sheet": d["dim_or_sheet"], "slug": d["label_or_slug"], "decision": d["draft_codebook_decision"],
                    "n": d["codebook_n_theses"]}
        else:
            item = {"label": d["label_or_slug"]}
        text = [tuple(x.split("=", 1)) for x in m["typed_text"].split(" | ")] if m["typed_text"] else []
        rows.append({"part": p, "item": item, "decision": m["decision"],
                     "ticked": m["ticked_boxes"].split("|") if m["ticked_boxes"] else [], "text": text,
                     "page": int(m["page"])})
    return rows


def audit_table(rows: list[dict]) -> None:
    """Released addition (new): the codebook audit as one row per label (same decision rule as score())."""
    out = ["# Codebook audit per label", "",
           "One domain expert reviewed an AI-drafted audit of the 75 locked labels (draft decision shown). "
           "The final decision uses the same rule as `score()`: the expert's tick when they revised the draft, "
           "otherwise the draft. The labels used in the paper were not changed.", "",
           "| dimension | label | theses | draft | expert decision | expert note |", "|---|---|---:|---|---|---|"]
    for r in rows:
        if r["part"] != "C":
            continue
        d = r["item"]["decision"]
        if r["decision"] == "revise":
            for opt in ("keep", "reword", "rename", "merge", "split", "unclear"):
                if opt in r["ticked"]:
                    d = opt
        d = {"reword definition/rules": "reword"}.get(d, d)
        note = "; ".join(b for _a, b in r["text"]).replace("|", "/")
        out.append(f"| {r['item']['sheet']} | {r['item']['slug']} | {r['item']['n']} | {r['item']['decision']} | "
                   f"{d} | {note} |")
    out += ["", "Proposed missing labels (expert decision): " + ", ".join(
        f"{r['item']['label']}: {r['decision']}" for r in rows if r["part"] == "CM"), ""]
    (OUT / "codebook_audit.md").write_text("\n".join(out), encoding="utf-8")


def main() -> int:
    rows = load_rows()
    score(rows)
    audit_table(rows)
    print("wrote", REPORT.relative_to(ROOT), "and", (OUT / "codebook_audit.md").relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())

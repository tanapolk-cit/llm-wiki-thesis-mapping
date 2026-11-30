"""score_expert_review.py - read the expert's ticks from the annotated review booklet and score them.

Inputs
  paper/revision/expert_review_booklet_ann.pdf      expert's marks (flattened: tick strokes + typed text)
  outputs/expert_review_print/expert_review_booklet.pdf   the unmarked booklet (same layout, used to locate boxes)
  outputs/expert_validation_draft/                  the AI draft the booklet was built from
  ops/validation/key_v2.csv                         the labelling model's TRIZ labels (corpus_version 3)
Outputs
  ops/validation/expert_review_marks.csv            one row per decision point: item, ticks, typed text
  outputs/expert_review_scores.md                   adopt/revise rates and expert-vs-model metrics
ASCII-only stdout.

How marks are read: every tick is a short stroke drawn over a box glyph; a stroke is assigned to the box whose glyph
it overlaps. Typed entries are text spans present in the annotated file but not in the original; each is assigned to
the decision group whose vertical span contains it and to the nearest field label on its left.
Decision groups start at each "Adopt" box, in booklet order: Part A (40), Part B rows (167) + one missing-label block
per thesis (40), codebook rows (75), proposed missing labels (4).
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import fitz
import openpyxl

ROOT = Path(__file__).resolve().parents[2]
ANN = ROOT / "paper" / "revision" / "expert_review_booklet_ann.pdf"
ORIG = ROOT / "outputs" / "expert_review_print" / "expert_review_booklet.pdf"
SRC = ROOT / "outputs" / "expert_validation_draft"
KEY = ROOT / "ops" / "validation" / "key_v2.csv"
MARKS = ROOT / "ops" / "validation" / "expert_review_marks.csv"
REPORT = ROOT / "outputs" / "expert_review_scores.md"
BOX = "□"
FIELD_LABELS = ["numbers):", "Minutes:", "type:", "labels:", "theme:", "name:", "change:", "to:", "Revise:"]


def field(text: str, label: str) -> str:
    m = re.search(r"- " + re.escape(label) + r"[^:\n]*:([^\n]*)", text)
    return m.group(1).strip() if m else ""


def spans(pg) -> list[tuple]:
    out = []
    for bl in pg.get_text("dict")["blocks"]:
        for ln in bl.get("lines", []):
            for sp in ln["spans"]:
                if sp["text"].strip():
                    out.append((sp["font"], sp["text"].strip(), tuple(round(v) for v in sp["bbox"])))
    return out


def new_strokes(a, b) -> list[tuple]:
    old = {tuple(round(v) for v in d["rect"]) for d in b.get_drawings()}
    out = []
    for d in a.get_drawings():
        r = tuple(round(v) for v in d["rect"])
        if r not in old and d.get("fill") is None and (r[2] - r[0]) < 15 and (r[3] - r[1]) < 15:
            out.append(r)
    return out


def load_draft():
    fa = sorted((SRC / "partA_TRIZ_blind").glob("*.md"))
    fb = sorted((SRC / "partB_check_labels").glob("*.md"))
    A = []
    for p in fa:
        t = p.read_text(encoding="utf-8").split("## Excerpt")[0]
        A.append({"id": p.stem.split("_", 1)[1], "app": field(t, "TRIZ applicable"),
                  "princ": {int(x) for x in re.findall(r"\d+", field(t, "Principles"))}})
    B, BM = [], []
    for p in fb:
        t = p.read_text(encoding="utf-8").split("## Excerpt")[0]
        tid = p.stem.split("_", 1)[1]
        for kind, n, name, body in re.findall(r"### (Topic|Method) (\d+): ([^\n]+)\n(.*?)(?=\n### |\n## |\Z)", t,
                                              re.S):
            B.append({"id": tid, "dim": kind.lower(), "label": name.strip(),
                      "verdict": field(body, "Your verdict"), "err": field(body, "If incorrect, error type")})
        BM.append({"id": tid, "topics": field(t, "Missing topic labels"), "methods": field(t, "Missing method labels"),
                   "nosuit": field(t, "No suitable label")})
    wb = openpyxl.load_workbook(SRC / "codebook_review_draft.xlsx", read_only=True)
    C = []
    for sheet in ("Topics", "Methods"):
        for r in wb[sheet].iter_rows(min_row=2, values_only=True):
            if r[1]:
                C.append({"sheet": sheet, "slug": r[1], "decision": r[9], "n": r[6]})
    CM = [{"label": r[1]} for r in wb["Missing labels"].iter_rows(min_row=2, values_only=True) if r[1]]
    return A, B, BM, C, CM


def main() -> int:
    a_doc, o_doc = fitz.open(ANN), fitz.open(ORIG)
    if len(a_doc) != len(o_doc):
        print("page count differs", len(a_doc), len(o_doc))
        return 1
    groups: list[dict] = []          # each: {'page','y0','boxes':[...], 'ticks':set(), 'text':[]}
    unmatched_ticks, stray_text = [], []
    for i in range(len(o_doc)):
        ow = o_doc[i].get_text("words")
        boxes = []
        for w in ow:
            if w[4].startswith(BOX):
                lab = w[4][1:] or "?"
                boxes.append({"x0": w[0], "y0": w[1], "y1": w[3], "label": lab, "ticked": False})
        boxes.sort(key=lambda b: (round(b["y0"]), b["x0"]))
        # split boxes into groups at each Adopt box (group may continue from previous page)
        page_groups = []
        for bx in boxes:
            if bx["label"].startswith("Adopt"):
                g = {"page": i + 1, "y0": bx["y0"], "boxes": [], "text": []}
                groups.append(g)
                page_groups.append(g)
            if groups:
                groups[-1]["boxes"].append(bx)
        # ticks
        for r in new_strokes(a_doc[i], o_doc[i]):
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            best = min(boxes, key=lambda b: math.hypot(b["x0"] + 3.5 - cx, (b["y0"] + b["y1"]) / 2 - cy),
                       default=None)
            if best and math.hypot(best["x0"] + 3.5 - cx, (best["y0"] + best["y1"]) / 2 - cy) < 9:
                best["ticked"] = True
            else:
                unmatched_ticks.append((i + 1, r))
        # typed text
        old = set(spans(o_doc[i]))
        for font, txt, bb in spans(a_doc[i]):
            if (font, txt, bb) in old or not font.startswith("Arial"):
                continue
            cy = (bb[1] + bb[3]) / 2
            owner = None
            for g in groups:
                if g["page"] == i + 1 and g["y0"] - 4 <= cy:
                    owner = g
            if owner is None:  # text above the first Adopt box on this page: previous group
                owner = groups[-len(page_groups) - 1] if len(groups) > len(page_groups) else None
            left = [w for w in ow if abs((w[1] + w[3]) / 2 - cy) < 7 and w[2] <= bb[0] + 2
                    and any(w[4].endswith(lbl) for lbl in FIELD_LABELS)]
            lab = max(left, key=lambda w: w[2])[4] if left else "below"
            if lab == "labels:":
                prev = [w for w in ow if abs((w[1] + w[3]) / 2 - cy) < 7 and w[2] < bb[0]]
                lab = "topic labels:" if any(w[4] == "topic" for w in prev) else "method labels:"
            if owner is None:
                stray_text.append((i + 1, txt))
            else:
                owner["text"].append((lab, txt))

    A, B, BM, C, CM = load_draft()
    # assign groups to items in booklet order
    order = [("A", x) for x in A]
    bi = 0
    for m in BM:
        while bi < len(B) and B[bi]["id"] == m["id"]:
            order.append(("B", B[bi]))
            bi += 1
        order.append(("BM", m))
    order += [("C", x) for x in C] + [("CM", x) for x in CM]
    print(f"decision groups found {len(groups)}, expected {len(order)}; unmatched ticks {len(unmatched_ticks)}; "
          f"stray text {len(stray_text)}")
    if len(groups) != len(order):
        return 1

    rows = []
    for (kind, item), g in zip(order, groups):
        ticked = [b["label"] for b in g["boxes"] if b["ticked"]]
        adopt = any(t.startswith("Adopt") for t in ticked)
        revise = any(t.startswith("Revise") or t.startswith("Reject") for t in ticked)
        decision = "adopt" if adopt and not revise else "revise" if revise and not adopt else \
            "both" if adopt else "blank"
        rows.append({"part": kind, "item": item, "decision": decision, "ticked": ticked, "text": g["text"],
                     "page": g["page"]})

    with open(MARKS, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "id", "item", "page", "decision", "ticked_boxes", "typed_text"])
        for r in rows:
            it = r["item"]
            name = it.get("label") or it.get("slug") or ""
            w.writerow([r["part"], it.get("id", ""), name, r["page"], r["decision"], "|".join(r["ticked"]),
                        " | ".join(f"{a}={b}" for a, b in r["text"])])
    score(rows)
    for p, t in unmatched_ticks:
        print("unmatched tick page", p, t)
    print("wrote", MARKS.relative_to(ROOT), "and", REPORT.relative_to(ROOT))
    return 0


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


if __name__ == "__main__":
    sys.exit(main())

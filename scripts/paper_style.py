"""Released copy of ops/scripts/paper_assets.py (style, tex, names) and rebuild_hubs.py (TRIZ) (vault). Logic unchanged; see scripts/PORTING.md for the edits."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import math

import numpy as np

from data_io import CODEBOOK_DIR, OUT as _OUT, parse_codebook

TRIZ = {
 "1":("1-segmentation","1 Segmentation"),"2":("2-taking-out","2 Taking out"),
 "3":("3-local-quality","3 Local quality"),"4":("4-asymmetry","4 Asymmetry"),
 "5":("5-merging","5 Merging"),"6":("6-universality","6 Universality"),
 "7":("7-nested-doll","7 Nested doll"),"8":("8-anti-weight","8 Anti-weight"),
 "9":("9-preliminary-anti-action","9 Preliminary anti-action"),
 "10":("10-preliminary-action","10 Preliminary action"),
 "11":("11-beforehand-cushioning","11 Beforehand cushioning"),
 "12":("12-equipotentiality","12 Equipotentiality"),
 "13":("13-the-other-way-round","13 The other way round"),
 "14":("14-spheroidality","14 Spheroidality"),"15":("15-dynamics","15 Dynamics"),
 "16":("16-partial-or-excessive-actions","16 Partial or excessive actions"),
 "17":("17-another-dimension","17 Another dimension"),
 "18":("18-mechanical-vibration","18 Mechanical vibration"),
 "19":("19-periodic-action","19 Periodic action"),
 "20":("20-continuity-of-useful-action","20 Continuity of useful action"),
 "21":("21-skipping","21 Skipping"),"22":("22-blessing-in-disguise","22 Blessing in disguise"),
 "23":("23-feedback","23 Feedback"),"24":("24-intermediary","24 Intermediary"),
 "25":("25-self-service","25 Self-service"),"26":("26-copying","26 Copying"),
 "27":("27-cheap-short-living-objects","27 Cheap short-living objects"),
 "28":("28-mechanics-substitution","28 Mechanics substitution"),
 "29":("29-pneumatics-and-hydraulics","29 Pneumatics and hydraulics"),
 "30":("30-flexible-shells-and-thin-films","30 Flexible shells and thin films"),
 "31":("31-porous-materials","31 Porous materials"),"32":("32-color-changes","32 Color changes"),
 "33":("33-homogeneity","33 Homogeneity"),
 "34":("34-discarding-and-recovering","34 Discarding and recovering"),
 "35":("35-parameter-changes","35 Parameter changes"),
 "36":("36-phase-transitions","36 Phase transitions"),
 "37":("37-thermal-expansion","37 Thermal expansion"),
 "38":("38-strong-oxidants","38 Strong oxidants"),
 "39":("39-inert-atmosphere","39 Inert atmosphere"),
 "40":("40-composite-materials","40 Composite materials"),
}

OUT = _OUT  # results/reproduced
DIMS = ("topics", "methods", "triz")
TOP = 8
RP = r">{\raggedright\arraybackslash}p"  # ragged-right paragraph column; the paper needs \usepackage{array}
# categorical slots 1-3 of the dataviz reference palette (validated; shape is the secondary encoding)
COL = {"topics": "#2a78d6", "methods": "#eb6834", "triz": "#1baf7a"}
SHAPE = {"topics": "o", "methods": "s", "triz": "^"}
THESIS, INK, INK2 = "#b9b8b2", "#0b0b0b", "#52514e"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})


def tex(s: str) -> str:
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")):
        s = s.replace(a, b)
    return s


def names() -> dict:
    cb = parse_codebook(CODEBOOK_DIR)
    out = {d: {s: f.get("label", s) for s, f in cb[d].items()} for d in ("topics", "methods")}
    out["triz"] = {n: f"\\#{n} {t.split(' ', 1)[1]}" for n, (_, t) in TRIZ.items()}
    return out



def layout(n: int, edges: np.ndarray, iters: int = 400, seed: int = 20261030) -> np.ndarray:
    """Fruchterman-Reingold spring layout in the unit square (deterministic for a seed)."""
    rng = np.random.default_rng(seed)
    pos = rng.random((n, 2))
    k = 1.0 / math.sqrt(n)
    t = 0.1
    for _ in range(iters):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.maximum(np.linalg.norm(delta, axis=2), 1e-4)
        disp = ((k * k / dist ** 2)[:, :, None] * delta).sum(axis=1)
        d = pos[edges[:, 0]] - pos[edges[:, 1]]
        dl = np.maximum(np.linalg.norm(d, axis=1), 1e-4)
        f = (dl / k)[:, None] * d
        np.add.at(disp, edges[:, 0], -f)
        np.add.at(disp, edges[:, 1], f)
        ln = np.maximum(np.linalg.norm(disp, axis=1), 1e-9)
        pos += disp / ln[:, None] * np.minimum(ln, t)[:, None]
        t *= 0.99
    return pos


def place_labels(fig, ax, items):
    """Greedy label placement: try offsets on growing rings around each point, keep the first that overlaps no
    earlier label; a leader line is drawn when the label had to move away from its point."""
    r = fig.canvas.get_renderer()
    taken = []
    rings = [(dx * s, dy * s) for s in (1, 2, 3, 4, 5, 6) for dx, dy in
             ((6, 4), (6, -10), (-6, 4), (-6, -10), (0, 10), (0, -14))]
    for xy, text in items:
        for k, (dx, dy) in enumerate(rings):
            a = ax.annotate(text, xy, xytext=(dx, dy), textcoords="offset points", fontsize=6.5, color=INK, zorder=5,
                            ha="left" if dx >= 0 else "right",
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
                            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.4) if k >= 6 else None)
            bb = a.get_window_extent(r).expanded(1.04, 1.15)
            if not any(bb.overlaps(o) for o in taken) or k == len(rings) - 1:
                taken.append(bb)
                break
            a.remove()

#!/usr/bin/env python3
"""paper_figures_v2.py - draft figures for paper outline v2 (Layers 1-2 + cohort trends), from the frozen label graph.

Reads ops/label_graph.json and the thesis frontmatter (department, academic_year_be); writes to paper/ (existing assets
are not touched):
  fig2_archetype_heatmap.pdf|png   topic x method lift heatmap (replaces Table II(a)); count printed in each cell
  fig3_cohort_trends.pdf|png       (a) department mix per cohort, (b) Mechanical: share of theses with selected labels
                                   per cohort, (c) within-cohort label similarity per department x cohort
  figB_department_heatmap.pdf|png  alternative to Table III: share of each department's theses per topic
  figM_mechanical_cohorts.pdf|png  alternative: Mechanical thesis-thesis graph, one panel per cohort
  numbers_v2.md                    every number shown in these figures + the cohort tests, with corpus_version
Deterministic (seed-fixed layout). ASCII-only stdout.

Usage: python ops/scripts/paper_figures_v2.py
"""
from __future__ import annotations
import json
import math
from collections import Counter, defaultdict
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap

from data_io import iter_theses
from paper_style import INK, INK2, OUT, names
from stats_core import chi2_sf, chi2_table
from data_io import now
from scoring_core import jaccard, load_graph, similarity

YEARS = ["2013", "2014", "2015"]  # academic years shown in C.E. (= B.E. - 543) for an international audience


def ce_year(fm) -> str:
    """Academic year of a thesis in C.E. (the frontmatter keeps academic_year_be)."""
    return str(int(fm.get("academic_year_be")) - 543)
DIMS = ("topics", "methods", "triz")
# reference palette (dataviz references/palette.md): categorical slots 1-7 in fixed order, sequential blue ramp
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
SEQ = ["#f0efec", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
MUTED, GRID, FAINT = "#898781", "#e1e0d9", "#d9d8d2"
MOULD = ["injection-mold-design", "injection-mold-fabrication", "injection-molding-trials", "plastic-flow-simulation"]
SHORT = {  # display names for slugs whose codebook names are too long for a one-column figure
    "engineering-technical-education": "Engineering education", "industrial-equipment-production": "Industrial equipment",
    "electric-power-energy": "Electric power & energy", "household-personal-products": "Household products",
    "electronics-instrumentation": "Electronics & instrumentation", "industrial-automation-handling": "Industrial automation",
    "machine-tools-maintenance": "Machine tools", "polymers-rubber-composites": "Polymers & composites",
    "academic-learning-administration": "Academic administration", "welding-joining-fabrication": "Welding & fabrication",
    "concrete-masonry-materials": "Concrete & masonry", "wood-furniture-products": "Wood & furniture",
    "robotics-autonomous-systems": "Robotics", "food-processing-service": "Food processing",
    "waste-recycling-valorization": "Waste recycling", "metals-surface-engineering": "Metals & surfaces",
    "communications-networks": "Communications", "enterprise-service-information": "Enterprise information systems",
    "structural-building-engineering": "Structural engineering", "manufacturing-productivity-quality": "Manufacturing productivity",
    "material-handling-machinery": "Material-handling machinery", "power-electronic-conversion": "Power electronics",
    "sensing-and-data-acquisition": "Sensing & data acquisition", "mechanical-property-testing": "Mechanical testing",
    "machining-cutting-and-tooling": "Machining & tooling", "welding-and-joining": "Welding processes",
    "composite-material-fabrication": "Composite fabrication", "material-characterization": "Material characterisation",
    "energy-generation-and-storage": "Energy generation & storage", "survey-and-user-evaluation": "Survey & user evaluation",
    "mechanical-design-and-prototyping": "Mechanical design & prototyping", "fluid-power-actuation": "Pneumatic & hydraulic",
    "signals-and-instrumentation": "Signals & instrumentation", "feedback-and-process-control": "Feedback control",
    "polymer-processing": "Polymer processing", "motor-motion-and-positioning": "Motor motion",
    "embedded-machine-automation": "Embedded automation", "data-communications-and-telemetry": "Data communications",
    "thermal-processing-and-cooling": "Thermal processing",
    "cementitious-material-processing": "Cementitious processing", "multimedia-and-elearning": "Multimedia & e-learning",
    "MOULD": "Injection mould (4 methods)",
}
plt.rcParams.update({"font.family": "serif", "font.size": 7, "axes.edgecolor": "#c3c2b7", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})


def short(slug: str, nm: dict, dim: str) -> str:
    if slug in SHORT:
        return SHORT[slug]
    return nm[dim].get(slug, slug).split(",")[0].replace(" and ", " & ")


def dshort(d: str) -> str:
    return d.replace(" Engineering Technology", "").replace("Information and Production Technology Management", "IPTM") \
            .replace("Civil and Environmental", "Civil & Env.")


def ink_on(hexcol: str) -> str:
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return "#ffffff" if 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.5 else INK


def save(fig, stem: str):
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=300)
    plt.close(fig)


def fold_mould(th: dict) -> dict:
    """Methods with the injection-mould block folded into one label (the four are always assigned together)."""
    out = {}
    for t, r in th.items():
        ms = [m for m in r["methods"] if m not in MOULD]
        if any(m in MOULD for m in r["methods"]):
            ms.append("MOULD")
        out[t] = ms
    return out


def fig2_heatmap(th, nm, N, lines):
    meth = fold_mould(th)
    t_n = Counter(x for r in th.values() for x in r["topics"])
    m_n = Counter(x for ms in meth.values() for x in ms)
    tm = Counter((x, m) for t, r in th.items() for x in r["topics"] for m in meth[t])
    lift = {p: n * N / (t_n[p[0]] * m_n[p[1]]) for p, n in tm.items()}
    # rows: the 9 most frequent topics; columns: each row's highest-lift method among pairs with n >= 8, then the most
    # frequent methods overall as context, up to 12 columns; columns ordered by the row where their lift peaks
    rows = [t for t, _ in t_n.most_common(9)]
    cols = []
    for t in rows:
        best = sorted((p for p in tm if p[0] == t and tm[p] >= 8), key=lambda p: (-lift[p], p[1]))[:1]
        cols += [m for _, m in best if m not in cols]
    cols += [m for m, _ in m_n.most_common() if m not in cols][: max(0, 12 - len(cols))]
    cols.sort(key=lambda m: min(range(len(rows)), key=lambda i: (-lift.get((rows[i], m), 0), i)))
    bounds = [0, 1, 2, 3, 5, 8, 12, 20]
    cmap, norm = ListedColormap(SEQ[:7]), BoundaryNorm(bounds, 7)
    Z = np.array([[lift.get((t, m), 0.0) if tm.get((t, m), 0) >= 3 else np.nan for m in cols] for t in rows])
    fig, ax = plt.subplots(figsize=(3.5, 3.55))
    im = ax.imshow(np.ma.masked_invalid(Z), cmap=cmap, norm=norm, aspect="auto")
    ax.set_facecolor("#fcfcfb")
    for i, t in enumerate(rows):
        for j, m in enumerate(cols):
            n = tm.get((t, m), 0)
            if n >= 3:
                ax.text(j, i, str(n), ha="center", va="center", fontsize=6, color=ink_on(SEQ[int(norm(Z[i, j]))]))
    ax.set_xticks(range(len(cols)), [short(m, nm, "methods") for m in cols], rotation=50, ha="right", fontsize=6.3)
    ax.set_yticks(range(len(rows)), [short(t, nm, "topics") for t in rows], fontsize=6.3)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5, len(cols)), minor=True); ax.set_yticks(np.arange(-.5, len(rows)), minor=True)
    ax.grid(which="minor", color="#fcfcfb", linewidth=1.2); ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, ticks=bounds)
    cb.set_label("lift (observed / expected)", fontsize=6.3); cb.ax.tick_params(labelsize=6, length=0); cb.outline.set_visible(False)
    fig.tight_layout()
    save(fig, "fig2_archetype_heatmap")
    lines += ["## Fig. 2 (draft) - topic x method lift heatmap",
              "rows = 9 most frequent topics; columns = each row's highest-lift method (pairs n >= 8), then the most "
              "frequent methods up to 12; injection-mould block folded; cells shown when n >= 3; colour = lift, "
              "number = theses", ""]
    for t in rows:
        lines.append(f"- {t}: " + "; ".join(f"{m} n={tm[(t, m)]} lift={lift[(t, m)]:.2f}" for m in cols if tm.get((t, m), 0) >= 3))
    lines.append("")


def cohort_tests(th, meta, lines):
    depts = sorted({d for _, d in meta.values()})
    lines += ["## Cohort tests - stratified chi-square, label x academic year within department", "",
              "| dimension | chi2 (not stratified) | df | p | chi2 (stratified) | df | p |", "|---|---:|---:|---:|---:|---:|---:|"]
    per = []
    for dim in DIMS:
        tb = defaultdict(int)
        for t, r in th.items():
            for lab in r[dim]:
                tb[(lab, meta[t][0])] += 1
        x0, df0, _ = chi2_table(tb)
        X = DF = 0
        for d in depts:
            tb = defaultdict(int)
            for t, r in th.items():
                if meta[t][1] == d:
                    for lab in r[dim]:
                        tb[(lab, meta[t][0])] += 1
            x, df, _ = chi2_table(tb)
            X, DF = X + x, DF + df
            per.append((d, dim, x, df, chi2_sf(x, df) if df else float("nan")))
        lines.append(f"| {dim} | {x0:.1f} | {df0} | {chi2_sf(x0, df0):.4f} | {X:.1f} | {DF} | {chi2_sf(X, DF):.4f} |")
    lines += ["", f"Per department (Bonferroni threshold 0.05/{len(per)} = {0.05 / len(per):.4f}):", "",
              "| department | dimension | chi2 | df | p |", "|---|---|---:|---:|---:|"]
    lines += [f"| {dshort(d)} | {dim} | {x:.1f} | {df} | {p:.4f} |" for d, dim, x, df, p in per]
    lines.append("")


def fig3_trends(th, meta, lines):
    depts = [d for d, _ in Counter(d for _, d in meta.values()).most_common()]
    by = {y: [t for t in th if meta[t][0] == y] for y in YEARS}
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(3.5, 5.6), gridspec_kw={"height_ratios": [1.0, 1.35, 1.45]})
    # (a) department mix, 100% horizontal stacked bars, 2px surface gaps
    lines += ["## Fig. 3 (draft) - cohort trends", "", "(a) department mix per cohort (theses, share of cohort)", ""]
    for i, y in enumerate(YEARS):
        left = 0.0
        n = len(by[y])
        for k, d in enumerate(depts):
            c = sum(1 for t in by[y] if meta[t][1] == d)
            w = c / n
            a1.barh(i, w, left=left, color=CAT[k], height=0.62, edgecolor="#fcfcfb", linewidth=1.0)
            if w >= 0.09:
                a1.text(left + w / 2, i, f"{100 * w:.0f}%", ha="center", va="center", fontsize=5.8, color=ink_on(CAT[k]))
            left += w
        lines.append(f"- {y} (n={n}): " + ", ".join(f"{dshort(d)} {sum(1 for t in by[y] if meta[t][1] == d)}" for d in depts))
    a1.set_yticks(range(3), [f"{y}\nn={len(by[y])}" for y in YEARS], fontsize=6.3)
    a1.invert_yaxis(); a1.set_xlim(0, 1); a1.set_xticks([])
    a1.spines["bottom"].set_visible(False); a1.spines["left"].set_visible(False); a1.tick_params(length=0)
    a1.set_title("(a) Department mix of each cohort", fontsize=7, loc="left", color=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=CAT[k]) for k in range(len(depts))]
    a1.legend(handles, [dshort(d) for d in depts], ncol=4, fontsize=5.6, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.02), handlelength=1.0, columnspacing=0.8, handletextpad=0.3)
    # (b) Mechanical: share of each cohort carrying selected labels
    mech = {y: [t for t in by[y] if meta[t][1].startswith("Mechanical")] for y in YEARS}
    series = [("Injection mould", lambda r: any(m in MOULD for m in r["methods"])),
              ("TRIZ #35", lambda r: "35" in r["triz"]),
              ("TRIZ #26", lambda r: "26" in r["triz"]),
              ("Design & prototyping", lambda r: "mechanical-design-and-prototyping" in r["methods"])]
    lines += ["", "(b) Mechanical: theses with the label / cohort size", ""]
    x = np.arange(3)
    ends = []
    for k, (lab, f) in enumerate(series):
        cnt = [sum(1 for t in mech[y] if f(th[t])) for y in YEARS]
        sh = [100 * c / len(mech[y]) for c, y in zip(cnt, YEARS)]
        a2.plot(x, sh, color=CAT[k], linewidth=2, marker="o", markersize=4, markeredgecolor="#fcfcfb", markeredgewidth=0.8)
        ends.append([sh[-1], lab])
        lines.append(f"- {lab}: " + ", ".join(f"{y} {c}/{len(mech[y])} ({s:.0f}%)" for y, c, s in zip(YEARS, cnt, sh)))
    ends.sort()
    for i in range(1, len(ends)):  # keep end labels >= 6 points apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 6.5)
    for yv, lab in ends:
        a2.text(2.08, yv, lab, fontsize=5.8, va="center", color=INK)
    a2.set_xticks(x, [f"{y}\nn={len(mech[y])}" for y in YEARS], fontsize=6.3)
    a2.set_xlim(-0.15, 2.85); a2.set_ylim(0, 70); a2.set_ylabel("% of Mechanical theses", fontsize=6.3)
    a2.grid(axis="y", color=GRID, linewidth=0.5); a2.set_axisbelow(True); a2.tick_params(length=0)
    a2.spines["left"].set_visible(False)
    a2.set_title("(b) Mechanical: projects converge on injection moulds", fontsize=7, loc="left", color=INK)
    # (c) within-cohort mean pooled-label Jaccard per department x cohort (masked when n < 5)
    pooled = {t: {f"{d[0]}:{x}" for d in DIMS for x in th[t][d]} for t in th}
    Z, ns = [], []
    for d in depts:
        row, nrow = [], []
        for y in YEARS:
            ids = [t for t in by[y] if meta[t][1] == d]
            ps = list(combinations(ids, 2))
            nrow.append(len(ids))
            row.append(sum(jaccard(pooled[i], pooled[j]) for i, j in ps) / len(ps) if len(ids) >= 5 else np.nan)
        Z.append(row); ns.append(nrow)
    Z = np.array(Z)
    bounds = [0, 0.06, 0.09, 0.12, 0.15, 0.18, 0.21, 0.25]
    cmap, norm = ListedColormap(SEQ[1:8]), BoundaryNorm(bounds, 7)
    a3.imshow(np.ma.masked_invalid(Z), cmap=cmap, norm=norm, aspect="auto")
    lines += ["", "(c) mean pairwise Jaccard of pooled labels within department x cohort (n < 5 masked)", ""]
    for i, d in enumerate(depts):
        for j in range(3):
            if np.isnan(Z[i, j]):
                a3.text(j, i, f"n={ns[i][j]}", ha="center", va="center", fontsize=5.6, color=MUTED)
            else:
                a3.text(j, i, f"{Z[i, j]:.2f}", ha="center", va="center", fontsize=6, color=ink_on(SEQ[1 + int(norm(Z[i, j]))]))
        lines.append(f"- {dshort(d)}: " + ", ".join(f"{y} n={ns[i][j]} " + ("-" if np.isnan(Z[i, j]) else f"{Z[i, j]:.3f}")
                                                  for j, y in enumerate(YEARS)))
    a3.set_xticks(range(3), YEARS, fontsize=6.3); a3.set_yticks(range(len(depts)), [dshort(d) for d in depts], fontsize=6.3)
    a3.tick_params(length=0)
    a3.set_xticks(np.arange(-.5, 3), minor=True); a3.set_yticks(np.arange(-.5, len(depts)), minor=True)
    a3.grid(which="minor", color="#fcfcfb", linewidth=1.2); a3.tick_params(which="minor", length=0)
    for s in a3.spines.values():
        s.set_visible(False)
    a3.set_title("(c) Similarity of theses within a cohort (mean Jaccard)", fontsize=7, loc="left", color=INK)
    fig.tight_layout(h_pad=1.2)
    save(fig, "fig3_cohort_trends")
    lines.append("")


def figB_departments(th, nm, meta, lines):
    depts = [d for d, _ in Counter(d for _, d in meta.values()).most_common()]
    share = {}
    cols = []
    for d in depts:
        ids = [t for t in th if meta[t][1] == d]
        c = Counter(x for t in ids for x in th[t]["topics"])
        share[d] = {k: 100 * v / len(ids) for k, v in c.items()}
        cols += [k for k, _ in c.most_common(2) if k not in cols]
    Z = np.array([[share[d].get(k, 0.0) for k in cols] for d in depts])
    bounds = [0, 1, 5, 10, 20, 30, 40, 55]
    cmap, norm = ListedColormap(SEQ[:7]), BoundaryNorm(bounds, 7)
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    im = ax.imshow(Z, cmap=cmap, norm=norm, aspect="auto")
    for i in range(len(depts)):
        for j in range(len(cols)):
            if Z[i, j] >= 5:
                ax.text(j, i, f"{Z[i, j]:.0f}", ha="center", va="center", fontsize=5.8, color=ink_on(SEQ[int(norm(Z[i, j]))]))
    ax.set_xticks(range(len(cols)), [short(k, nm, "topics") for k in cols], rotation=50, ha="right", fontsize=6)
    ax.set_yticks(range(len(depts)), [f"{dshort(d)} ({sum(1 for v in meta.values() if v[1] == d)})" for d in depts], fontsize=6.3)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5, len(cols)), minor=True); ax.set_yticks(np.arange(-.5, len(depts)), minor=True)
    ax.grid(which="minor", color="#fcfcfb", linewidth=1.2); ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, ticks=bounds)
    cb.set_label("% of the department's theses", fontsize=6.3); cb.ax.tick_params(labelsize=6, length=0); cb.outline.set_visible(False)
    fig.tight_layout()
    save(fig, "figB_department_heatmap")
    lines += ["## Fig. B (alternative to Table III) - % of each department's theses per topic", "",
              "columns = each department's two most frequent topics", ""]
    for i, d in enumerate(depts):
        lines.append(f"- {dshort(d)}: " + ", ".join(f"{k} {Z[i, j]:.1f}" for j, k in enumerate(cols) if Z[i, j] > 0))
    lines.append("")


def figM_mechanical(th, meta, lines, thr=0.5):
    w = {"methods": 1 / 3, "topics": 1 / 3, "triz": 1 / 3}
    ids = sorted(t for t in th if meta[t][1].startswith("Mechanical"))
    idx = {t: i for i, t in enumerate(ids)}
    S = np.eye(len(ids))
    for i, j in combinations(ids, 2):
        S[idx[i], idx[j]] = S[idx[j], idx[i]] = similarity(th[i], th[j], w)
    E = [(i, j, S[idx[i], idx[j]]) for i, j in combinations(ids, 2) if S[idx[i], idx[j]] >= thr]
    # classical MDS on distance 1 - similarity (deterministic); theses with identical labels get a small golden-angle
    # spiral offset so that they do not hide each other
    D2 = (1 - S) ** 2
    J = np.eye(len(ids)) - 1 / len(ids)
    vals, vecs = np.linalg.eigh(-0.5 * J @ D2 @ J)
    pos = vecs[:, -2:] * np.sqrt(np.maximum(vals[-2:], 0))
    pos = pos * np.sign(pos[np.abs(pos).argmax(axis=0), [0, 1]])  # fixed orientation: largest coordinate positive
    seen = defaultdict(int)
    for t in ids:
        key = tuple(np.round(pos[idx[t]], 4))
        k = seen[key]; seen[key] += 1
        if k:
            a = k * 2.39996
            pos[idx[t]] += 0.012 * math.sqrt(k) * np.array([math.cos(a), math.sin(a)])
    mould = {t for t in ids if any(m in MOULD for m in th[t]["methods"])}
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.5))
    lines += ["## Fig. M (alternative) - Mechanical thesis-thesis graph per cohort", "",
              f"edges: 3-dimension label similarity >= {thr}; layout fixed over all {len(ids)} Mechanical theses "
              f"({len(E)} edges); orange = injection-mould project", ""]
    for ax, y in zip(axes, YEARS):
        cur = {t for t in ids if meta[t][0] == y}
        ax.scatter(pos[:, 0], pos[:, 1], s=6, c=FAINT, linewidths=0, zorder=1)
        ec = [(i, j, s) for i, j, s in E if i in cur and j in cur]
        for i, j, s in sorted(ec, key=lambda e: e[2]):
            g = 1 - (s - thr) / (1 - thr)  # 0 = strongest
            ax.plot(*zip(pos[idx[i]], pos[idx[j]]), color=str(0.35 + 0.45 * g), linewidth=0.3 + 1.1 * (1 - g), zorder=2)
        for t in cur:
            ax.scatter(*pos[idx[t]], s=16, c=CAT[1] if t in mould else CAT[0], edgecolors="#fcfcfb", linewidths=0.6, zorder=3)
        m = len(cur & mould)
        ax.set_title(f"{y}  (n={len(cur)}, {m} mould)", fontsize=7, color=INK)
        ax.set_axis_off()
        lines.append(f"- {y}: n={len(cur)}, mould {m}, edges within cohort {len(ec)}")
    h = [plt.Line2D([], [], marker="o", ls="", color=CAT[1], label="injection-mould project"),
         plt.Line2D([], [], marker="o", ls="", color=CAT[0], label="other Mechanical thesis"),
         plt.Line2D([], [], marker="o", ls="", color=FAINT, label="other cohorts"),
         plt.Line2D([], [], color="0.35", lw=1.4, label="darker / thicker = more shared labels")]
    fig.legend(handles=h, loc="lower center", ncol=4, fontsize=6.3, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "figM_mechanical_cohorts")
    lines.append("")


def main() -> int:
    g = load_graph()
    th, N, nm = g["theses"], len(g["theses"]), names()
    meta = {str(fm["id"]): (ce_year(fm), str(fm.get("department"))) for _, fm, _, _ in iter_theses()}
    lines = [f"# Paper numbers v2 (generated {now()} by paper_figures_v2.py; corpus_version {g.get('corpus_version')}; N = {N})", ""]
    fig2_heatmap(th, nm, N, lines)
    cohort_tests(th, meta, lines)
    fig3_trends(th, meta, lines)
    figB_departments(th, nm, meta, lines)
    figM_mechanical(th, meta, lines)
    (OUT / "numbers_v2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote paper/: fig2_archetype_heatmap, fig3_cohort_trends, figB_department_heatmap, figM_mechanical_cohorts "
          f"(.pdf+.png), numbers_v2.md (N={N}, corpus_version {g.get('corpus_version')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

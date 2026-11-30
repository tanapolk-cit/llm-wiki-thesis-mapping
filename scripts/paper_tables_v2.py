#!/usr/bin/env python3
"""paper_tables_v2.py - cohort tables and the relatedness explainer figure for paper outline v2 (Layers 1-2).

Reads ops/label_graph.json, ops/scores/connectedness.csv and the thesis frontmatter; writes to paper/ (existing assets are
not touched):
  table1_labels_by_year.tex        top-5 topics / methods / TRIZ principles: % of each cohort's theses
  table2_archetypes_by_year.tex    top-5 label pairs per cohort for topic x method, topic x TRIZ, method x TRIZ
  table3_departments_by_year.tex   per department and cohort: n, most frequent topic (% of cohort), two most frequent TRIZ
  table4_graph_by_cohort.tex       graph statistics per cohort + within-cohort relatedness per department x cohort
  fig_relatedness_example.pdf|png  worked example (t1000): labels, shared labels, Jaccard, connectedness, strength
  numbers_tables_v2.md             every number in these assets, with corpus_version
Relatedness everywhere is the Jaccard overlap of the pooled label sets (as in scoring.connectedness). ASCII-only stdout.

Usage: python ops/scripts/paper_tables_v2.py
"""
from __future__ import annotations
import csv
import math
from collections import Counter, defaultdict
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np

from data_io import OUT as _RO, iter_theses
from paper_style import INK, INK2, OUT, names, tex
from paper_figures_v2 import CAT, FAINT, MOULD, MUTED, YEARS, ce_year, dshort, save, short
from data_io import now
from scoring_core import jaccard, load_graph

DIMS = ("topics", "methods", "triz")
NS = {"topics": "t", "methods": "m", "triz": "z"}
MIN_N = 5  # cohort cells with fewer theses are not reported


def pooled(r: dict) -> set:
    return {f"{NS[d]}:{x}" for d in DIMS for x in r[d]}


def label_name(dim: str, slug: str, nm: dict) -> str:
    if slug == "MOULD":
        return "Injection mould (4 methods)"
    if dim == "triz":
        return nm["triz"][slug]  # already TeX-escaped, e.g. "\#1 Segmentation"
    return tex(short(slug, nm, dim))


def folded(r: dict, dim: str) -> list:
    if dim != "methods":
        return list(r[dim])
    ms = [m for m in r["methods"] if m not in MOULD]
    return ms + (["MOULD"] if any(m in MOULD for m in r["methods"]) else [])


def table1(th, nm, by, lines):
    blocks, cells = {}, {}
    for d in DIMS:
        tot = Counter(x for r in th.values() for x in r[d])
        top = [x for x, _ in sorted(tot.items(), key=lambda kv: (-kv[1], kv[0]))[:5]]
        blocks[d] = top
        for x in top:
            cells[(d, x)] = [100 * sum(1 for t in by[y] if x in th[t][d]) / len(by[y]) for y in YEARS]
    rows = []
    for k in range(5):
        c = []
        for d in DIMS:
            x = blocks[d][k]
            c += [label_name(d, x, nm)] + [f"{v:.0f}" for v in cells[(d, x)]]
        rows.append(" & ".join(c) + r" \\")
    yh = " & ".join(f"'{y[2:]}" for y in YEARS)
    body = [r"\begin{table*}[t]", r"\centering",
            r"\caption{Five most frequent labels per dimension: share of each cohort's theses (\%). Cohorts: academic years "
            + ", ".join(f"{y} ($n={len(by[y])}$)" for y in YEARS) + ".}",
            r"\label{tab:labels}", r"\footnotesize", r"\setlength{\tabcolsep}{3pt}",
            r"\begin{tabular}{l r r r @{\hspace{10pt}} l r r r @{\hspace{10pt}} l r r r}", r"\hline",
            r"\multicolumn{4}{c}{Topic} & \multicolumn{4}{c}{Method} & \multicolumn{4}{c}{TRIZ principle} \\",
            f"label & {yh} & label & {yh} & principle & {yh} \\\\", r"\hline", *rows, r"\hline", r"\end{tabular}",
            r"\end{table*}"]
    (OUT / "table1_labels_by_year.tex").write_text("\n".join(body) + "\n", encoding="utf-8")
    lines += ["## Table I v2 - top-5 labels, % of each cohort", ""]
    for d in DIMS:
        for x in blocks[d]:
            lines.append(f"- {d} {x}: " + ", ".join(f"{y} {v:.1f}%" for y, v in zip(YEARS, cells[(d, x)])))
    lines.append("")


def table2(th, nm, by, lines):
    """Archetypes per cohort: pairs with within-cohort lift > 1, ranked by count (ties: higher lift, then name)."""
    kinds = [("topics", "methods", "Topic $\\times$ method"), ("topics", "triz", "Topic $\\times$ TRIZ"),
             ("methods", "triz", "Method $\\times$ TRIZ")]
    rows = []
    lines += ["## Table II v2 - top-5 archetype pairs per cohort (within-cohort lift > 1, ranked by n)", ""]
    for a, b, title in kinds:
        top = {}
        for y in YEARS:
            ids, n = by[y], len(by[y])
            ca = Counter(x for t in ids for x in folded(th[t], a))
            cb = Counter(x for t in ids for x in folded(th[t], b))
            cp = Counter((x, z) for t in ids for x in folded(th[t], a) for z in folded(th[t], b))
            cand = [(p, k, k * n / (ca[p[0]] * cb[p[1]])) for p, k in cp.items()]
            cand = [c for c in cand if c[2] > 1]
            top[y] = sorted(cand, key=lambda c: (-c[1], -c[2], c[0]))[:5]
            lines.append(f"- {a} x {b} {y}: " + "; ".join(f"{p[0]} + {p[1]} n={k} lift={l:.2f}" for p, k, l in top[y]))
        rows.append(r"\multicolumn{6}{l}{\textit{" + title + r"}} \\")
        for k in range(5):
            c = []
            for y in YEARS:
                if k < len(top[y]):
                    (x, z), cnt, _ = top[y][k]
                    c += [label_name(a, x, nm) + r" $\times$ " + label_name(b, z, nm), str(cnt)]
                else:
                    c += ["", ""]
            rows.append(" & ".join(c) + r" \\")
        rows.append(r"\hline")
    col = r">{\raggedright\arraybackslash}p{0.27\textwidth}"
    body = [r"\begin{table*}[t]", r"\centering",
            r"\caption{Innovation archetypes per cohort: the five most frequent label pairs among pairs that co-occur more "
            r"often than expected (lift $>1$ within the cohort); $n$ = theses with both labels.}",
            r"\label{tab:archetypes}", r"\footnotesize", r"\setlength{\tabcolsep}{3pt}",
            r"\begin{tabular}{" + f"{col} r {col} r {col} r" + "}", r"\hline",
            " & ".join(f"\\multicolumn{{2}}{{c}}{{{y} ($n={len(by[y])}$)}}" for y in YEARS) + r" \\", r"\hline",
            *rows, r"\end{tabular}", r"\end{table*}"]
    (OUT / "table2_archetypes_by_year.tex").write_text("\n".join(body) + "\n", encoding="utf-8")
    lines.append("")


def table3(th, nm, meta, by, lines):
    depts = [d for d, _ in Counter(m[1] for m in meta.values()).most_common()]
    rows = []
    lines += ["## Table III v2 - departments by cohort (cells with n < 5 not reported)", ""]
    for d in depts:
        ns, tops, zs = [], [], []
        for y in YEARS:
            ids = [t for t in by[y] if meta[t][1] == d]
            ns.append(str(len(ids)))
            if len(ids) < MIN_N:
                tops.append("--"); zs.append("--")
                lines.append(f"- {dshort(d)} {y}: n={len(ids)} (not reported)")
                continue
            tc = Counter(x for t in ids for x in th[t]["topics"])
            zc = Counter(x for t in ids for x in th[t]["triz"])
            (tt, tn), = sorted(tc.items(), key=lambda kv: (-kv[1], kv[0]))[:1]
            z2 = [z for z, _ in sorted(zc.items(), key=lambda kv: (-kv[1], int(kv[0])))[:2]]
            tops.append(f"{tex(short(tt, nm, 'topics'))} ({100 * tn / len(ids):.0f})")
            zs.append(", ".join(f"\\#{z}" for z in z2))
            lines.append(f"- {dshort(d)} {y}: n={len(ids)}, top topic {tt} {100 * tn / len(ids):.1f}%, top TRIZ {z2}")
        # TRIZ columns dropped from the table (2026-10-31: #numbers alone are not readable); zs stays in the numbers file.
        total = sum(int(x) for x in ns)
        rows.append(f"{tex(dshort(d))} & " + " & ".join(ns) + f" & {total} & " + " & ".join(tops) + r" \\")
    col = r">{\raggedright\arraybackslash}p{0.2\textwidth}"
    yn = [len(by[y]) for y in YEARS]
    body = [r"\begin{table*}[t]", r"\centering",
            r"\caption{Department profiles per cohort: number of theses and the most frequent topic (\% of the department's "
            r"theses in that cohort). Cohorts with fewer than 5 theses are not reported (--).}",
            r"\label{tab:departments}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
            r"\begin{tabular}{l r r r r " + f"{col} {col} {col}" + r"}", r"\hline",
            r" & \multicolumn{4}{c}{Theses ($n$)} & \multicolumn{3}{c}{Most frequent topic (\%)} \\",
            r"department & " + " & ".join(YEARS) + r" & total & " + " & ".join(YEARS) + r" \\", r"\hline", *rows, r"\hline",
            r"all & " + " & ".join(str(n) for n in yn) + f" & {sum(yn)} & & & " + r"\\", r"\hline",
            r"\end{tabular}", r"\end{table*}"]
    (OUT / "table3_departments_by_year.tex").write_text("\n".join(body) + "\n", encoding="utf-8")
    lines.append("")


def table4(th, meta, by, conn, lines):
    P = {t: pooled(r) for t, r in th.items()}
    lo = set(sorted(th, key=lambda t: (float(conn[t]["strength"]), t))[: len(th) // 10])

    def med(x):
        x = sorted(x); n = len(x)
        return x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2

    lines += ["## Table IV v2 - graph statistics by cohort", "",
              f"periphery = bottom decile of strength over the whole corpus ({len(lo)} theses)", ""]
    ra = []
    for y in YEARS + ["all"]:
        ids = list(th) if y == "all" else by[y]
        ps = list(combinations(ids, 2))
        linked = sum(1 for i, j in ps if P[i] & P[j]) / len(ps)
        mj = sum(jaccard(P[i], P[j]) for i, j in ps) / len(ps)
        mb = med([int(conn[t]["co_label_neighbours"]) for t in ids])
        ms = med([float(conn[t]["strength"]) for t in ids])
        per = sum(1 for t in ids if t in lo)
        ra.append(f"{'All' if y == 'all' else y} & {len(ids)} & {100 * linked:.0f} & {mj:.3f} & {mb:g} & {ms:.1f} & "
                  f"{per} ({100 * per / len(ids):.0f}) \\\\")
        lines.append(f"- {y}: n={len(ids)}, linked pairs {100 * linked:.1f}%, mean J {mj:.4f}, median C {mb}, "
                     f"median S {ms:.2f}, periphery {per}")
    depts = [d for d, _ in Counter(m[1] for m in meta.values()).most_common()]
    rb = []
    lines += ["", "within-cohort mean pooled Jaccard, department x cohort (n < 5 not reported)", ""]
    for d in depts:
        c = []
        for y in YEARS:
            ids = [t for t in by[y] if meta[t][1] == d]
            if len(ids) < MIN_N:
                c.append("--")
                continue
            ps = list(combinations(ids, 2))
            c.append(f"{sum(jaccard(P[i], P[j]) for i, j in ps) / len(ps):.2f}")
        rb.append(f"{tex(dshort(d))} & " + " & ".join(c) + r" \\")
        lines.append(f"- {dshort(d)}: " + ", ".join(f"{y} {v}" for y, v in zip(YEARS, c)))
    body = [r"\begin{table}[t]", r"\centering",
            r"\caption{Relatedness and connectedness by cohort. Linked = \% of thesis pairs sharing at least one label; "
            r"$\bar J$ = mean pairwise Jaccard; $C$, $S$ = medians of binary connectedness and strength (whole corpus); "
            r"periphery = theses in the lowest strength decile (\% of cohort).}",
            r"\label{tab:graph}", r"\footnotesize", r"\setlength{\tabcolsep}{3pt}",
            r"\begin{tabular}{l r r r r r r}", r"\hline",
            r"\multicolumn{7}{l}{\textit{(a) Cohorts}} \\",
            r"cohort & $n$ & linked & $\bar J$ & $C$ & $S$ & periphery \\", r"\hline", *ra, r"\hline",
            r"\multicolumn{7}{l}{\textit{(b) Within-cohort $\bar J$ by department}} \\",
            r"department & \multicolumn{2}{r}{2013} & \multicolumn{2}{r}{2014} & \multicolumn{2}{r}{2015} \\", r"\hline",
            *[_span(r) for r in rb], r"\hline", r"\end{tabular}", r"\end{table}"]
    (OUT / "table4_graph_by_cohort.tex").write_text("\n".join(body) + "\n", encoding="utf-8")
    lines.append("")


def _span(row: str) -> str:
    """'Dept & a & b & c \\\\' -> each value spanning two columns."""
    head, *vals = row.replace(r" \\", "").split(" & ")
    return head + " & " + " & ".join(f"\\multicolumn{{2}}{{r}}{{{v}}}" for v in vals) + r" \\"


def fig_example(th, nm, conn, lines, tid="t1000", nbs=("t1284", "t1016", "t1018")):
    """Worked example of the graph measures: one thesis, its labels, three neighbours and their Jaccard overlap."""
    P = {t: pooled(r) for t, r in th.items()}
    labs = sorted(P[tid], key=lambda s: ("tmz".index(s[0]), s))
    col = {"t": CAT[0], "m": CAT[1], "z": CAT[2]}
    fig, ax = plt.subplots(figsize=(3.5, 3.1))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_axis_off()
    lx = np.linspace(0.07, 0.93, len(labs))
    lpos = {s: (x, 0.50) for s, x in zip(labs, lx)}
    t0 = (0.5, 0.95)
    nx = np.linspace(0.18, 0.82, len(nbs))
    npos = {n: (x, 0.12) for n, x in zip(nbs, nx)}

    def disp(s):
        d, slug = {"t": "topics", "m": "methods", "z": "triz"}[s[0]], s[2:]
        return ("#" + slug) if d == "triz" else short(slug, nm, d).replace(" & ", " &\n")

    for s in labs:  # thesis -> label edges (unweighted)
        ax.plot(*zip(t0, lpos[s]), color=FAINT, lw=0.9, zorder=1)
    for n in nbs:
        for s in P[n] & P[tid]:
            ax.plot(*zip(npos[n], lpos[s]), color="#b9b8b2", lw=0.9, zorder=1)
    for s in labs:
        ax.scatter(*lpos[s], s=55, marker="s", c=col[s[0]], edgecolors="#fcfcfb", linewidths=0.8, zorder=3)
        ax.text(lpos[s][0] - 0.01, lpos[s][1] + 0.035, disp(s).replace(" &\n", " & "), fontsize=5.4, ha="left",
                va="bottom", color=INK, rotation=38, rotation_mode="anchor")
    ax.scatter(*t0, s=90, c=INK2, zorder=3)
    ax.text(t0[0] + 0.03, t0[1], f"{tid}  ($|L|={len(P[tid])}$)", fontsize=6.5, va="center", color=INK)
    rows = []
    for n in nbs:
        sh, un = len(P[n] & P[tid]), len(P[n] | P[tid])
        j = sh / un
        ax.scatter(*npos[n], s=70, c=INK2, zorder=3)
        ax.text(npos[n][0], npos[n][1] - 0.06, f"{n} ($|L|={len(P[n])}$)\nshared {sh}, $J={sh}/{un}={j:.2f}$",
                fontsize=5.6, ha="center", va="top", color=INK)
        rows.append((n, len(P[n]), sh, un, j))
    c, s = int(conn[tid]["co_label_neighbours"]), float(conn[tid]["strength"])
    ax.text(0.02, 0.93, f"connectedness $C$ = {c} theses share $\\geq$1 label\nstrength $S=\\sum J$ = {s:.1f}",
            fontsize=5.8, color=INK, va="top", zorder=4,
            bbox=dict(boxstyle="round,pad=0.2", fc="#fcfcfb", ec="none"))
    h = [plt.Line2D([], [], marker="s", ls="", color=col[k], label=v, markersize=4.5)
         for k, v in (("t", "topic"), ("m", "method"), ("z", "TRIZ"))]
    ax.legend(handles=h, loc="upper right", fontsize=5.6, frameon=False, ncol=3, handletextpad=0.2, columnspacing=0.6,
              bbox_to_anchor=(1.0, 0.84))
    fig.tight_layout(pad=0.2)
    save(fig, "fig_relatedness_example")
    lines += ["## Fig. relatedness example", "", f"- {tid}: |L|={len(P[tid])}, C={c}, S={s}"]
    lines += [f"- {n}: |L|={ln}, shared {sh}, union {un}, J={j:.4f}" for n, ln, sh, un, j in rows]
    lines.append("")


def fig_archetype_trends(th, nm, by, dept, lines, k=5, min_n=10, dominant=2 / 3):
    """Archetype trends: for each pair type, the k pairs with overall lift > 1 and n >= min_n whose cohort shares sum
    highest (each cohort weighs equally), plotted as % of each cohort's theses. Line colour = the department that
    supplies >= `dominant` of the pair's theses (same colours as the department-mix panel); grey dashed = several
    departments. Markers differ within a panel."""
    order = [d for d, _ in Counter(dept.values()).most_common()]
    dcol = {d: CAT[i] for i, d in enumerate(order)}
    marks = ["o", "s", "^", "D", "v"]
    used = set()
    kinds = [("topics", "methods", "(a) Topic $\\times$ method"), ("topics", "triz", "(b) Topic $\\times$ TRIZ"),
             ("methods", "triz", "(c) Method $\\times$ TRIZ")]
    N = len(th)

    def nice(dim, slug):
        return label_name(dim, slug, nm).replace("\\#", "#").replace("\\&", "&").replace(" (4 methods)", "")

    # v3 layout: each panel's line key sits to its right (labels wrapped at the "x"), so no legend block below
    fig = plt.figure(figsize=(7.16, 1.95))
    gs = fig.add_gridspec(1, 3, wspace=1.3)
    axes = [fig.add_subplot(gs[0, 0])]
    axes += [fig.add_subplot(gs[0, i], sharey=axes[0]) for i in (1, 2)]
    lines += ["## Fig. archetype trends", "",
              f"pairs: overall lift > 1 and n >= {min_n}; top {k} by summed cohort share; values = % of cohort", ""]
    x = np.arange(len(YEARS))
    for ax, (a, b, title) in zip(axes, kinds):
        ca = Counter(v for t in th for v in folded(th[t], a))
        cb = Counter(v for t in th for v in folded(th[t], b))
        cp = Counter((u, v) for t in th for u in folded(th[t], a) for v in folded(th[t], b))
        share = {p: [100 * sum(1 for t in by[y] if p[0] in folded(th[t], a) and p[1] in folded(th[t], b)) / len(by[y])
                     for y in YEARS] for p in cp}
        cand = [p for p in cp if cp[p] >= min_n and cp[p] * N / (ca[p[0]] * cb[p[1]]) > 1]
        top = sorted(cand, key=lambda p: (-sum(share[p]), p))[:k]
        for c, p in enumerate(top):
            dc = Counter(dept[t] for t in th if p[0] in folded(th[t], a) and p[1] in folded(th[t], b))
            (d0, n0), = dc.most_common(1)
            single = n0 / cp[p] >= dominant
            used.add(d0 if single else "mixed")
            ax.plot(x, share[p], color=dcol[d0] if single else INK2, lw=2 if single else 1.5,
                    ls="-" if single else (0, (3, 1.5)), marker=marks[c], ms=4.5, mec="#fcfcfb", mew=0.8,
                    label=f"{nice(a, p[0])} $\\times$\n{nice(b, p[1])}")
            lines.append(f"- {a} x {b}: {p[0]} + {p[1]}: " + ", ".join(f"{y} {v:.1f}%" for y, v in zip(YEARS, share[p]))
                         + f" (n={cp[p]}, lift={cp[p] * N / (ca[p[0]] * cb[p[1]]):.2f}); departments "
                         + ", ".join(f"{dshort(d)} {m}" for d, m in dc.most_common()))
        ax.set_title(title, fontsize=7, loc="left", color=INK)
        ax.set_xticks(x, [f"{y}\nn={len(by[y])}" for y in YEARS], fontsize=6)
        ax.set_xlim(-0.2, 2.2)
        ax.grid(axis="y", color="#e1e0d9", lw=0.5); ax.set_axisbelow(True); ax.tick_params(length=0, labelsize=6)
        ax.spines["left"].set_visible(False)
        ax.legend(loc="center left", bbox_to_anchor=(1.03, 0.5), fontsize=5.2, frameon=False, handlelength=2.0,
                  borderaxespad=0, labelspacing=0.55, handletextpad=0.5)
    for ax in axes[1:]:
        ax.tick_params(labelleft=False)
    axes[0].set_ylabel("% of the cohort's theses", fontsize=6.3)
    axes[0].set_ylim(0, 16)
    axes[0].set_yticks([0, 4, 8, 12, 16])
    key = [plt.Line2D([], [], ls="", label="line colour (department with $\\geq$ 2/3 of the pair's theses):")]
    key += [plt.Line2D([], [], color=dcol[d], lw=2, label=dshort(d)) for d in order if d in used]
    if "mixed" in used:
        key.append(plt.Line2D([], [], color=INK2, lw=1.5, ls=(0, (3, 1.5)), label="several departments"))
    fig.legend(handles=key, loc="lower center", ncol=len(key), fontsize=5.6, frameon=False, bbox_to_anchor=(0.5, 0.0),
               handlelength=2.0, columnspacing=1.2, handletextpad=0.4)
    fig.subplots_adjust(left=0.06, right=0.82, top=0.9, bottom=0.27)
    for ext in ("pdf", "png"):  # tight bbox: the line keys sit right of the axes
        fig.savefig(OUT / f"fig_archetype_trends_v3.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    lines.append("")


def fig_connectedness(th, by, dept, conn, lines):
    """Relatedness and connectedness without node-link drawings: (a) strength per department with the periphery
    threshold, (b) mean within-cohort Jaccard per department across cohorts, (c) mean Jaccard between departments."""
    P = {t: pooled(r) for t, r in th.items()}
    order = [d for d, _ in Counter(dept.values()).most_common()]
    dcol = {d: CAT[i] for i, d in enumerate(order)}
    marks = ["o", "s", "^", "D", "v", "P", "X"]
    lo = sorted(th, key=lambda t: (float(conn[t]["strength"]), t))[: len(th) // 10]
    thr = max(float(conn[t]["strength"]) for t in lo)
    # v3 layout: the (b) line key gets its own slot between (b) and (c) instead of a block below the axes
    fig = plt.figure(figsize=(7.16, 2.0))
    gs = fig.add_gridspec(1, 4, width_ratios=[1.1, 0.95, 0.45, 1.0], wspace=0.75)
    a1, a2, a3 = (fig.add_subplot(gs[0, i]) for i in (0, 1, 3))
    akey = fig.add_subplot(gs[0, 2]); akey.set_axis_off()
    lines += ["## Fig. connectedness", "", f"periphery threshold (bottom decile of strength, {len(lo)} theses): S <= {thr:.2f}", ""]
    # (a) strength per department
    data = [[float(conn[t]["strength"]) for t in th if dept[t] == d] for d in order]
    bp = a1.boxplot(data, vert=False, widths=0.55, patch_artist=True, showfliers=True,
                    flierprops=dict(marker="o", ms=2.5, mfc=MUTED, mec="none"),
                    medianprops=dict(color=INK, lw=1.2), whiskerprops=dict(color=MUTED, lw=0.8),
                    capprops=dict(color=MUTED, lw=0.8))
    for patch, d in zip(bp["boxes"], order):
        patch.set_facecolor(dcol[d]); patch.set_alpha(0.85); patch.set_edgecolor("#fcfcfb")
    a1.axvline(thr, color=INK2, lw=0.8, ls=(0, (3, 2)))
    a1.text(thr, len(order) + 0.75, " periphery", fontsize=5.6, color=INK2, va="center", ha="right")
    a1.set_yticks(range(1, len(order) + 1), [dshort(d) for d in order], fontsize=6.2)
    a1.set_ylim(len(order) + 1.0, 0.4)
    a1.set_xlabel("strength $S$ (summed overlap)", fontsize=6.3)
    for i, d in enumerate(order, 1):
        k = sum(1 for t in lo if dept[t] == d)
        a1.text(1.02, i, f"{k}/{len(data[i - 1])}", transform=a1.get_yaxis_transform(), fontsize=5.6, va="center",
                color=INK2)
        lines.append(f"- {dshort(d)}: n={len(data[i - 1])}, median S={np.median(data[i - 1]):.1f}, periphery {k}")
    a1.set_title("(a) Strength $S$ by department", fontsize=7, loc="left", color=INK)
    # (b) within-cohort relatedness per department
    x = np.arange(len(YEARS))
    lines += ["", "within-cohort mean Jaccard (n >= 5)", ""]
    omitted = []
    for i, d in enumerate(order):
        ys = []
        for y in YEARS:
            ids = [t for t in by[y] if dept[t] == d]
            ps = list(combinations(ids, 2))
            ys.append(sum(jaccard(P[a], P[b]) for a, b in ps) / len(ps) if len(ids) >= MIN_N else np.nan)
        mech = d.startswith("Mechanical")
        a2.plot(x, ys, color=dcol[d], lw=2.2 if mech else 1.2, marker=marks[i], ms=4.2 if mech else 3.4,
                mec="#fcfcfb", mew=0.6, alpha=1 if mech else 0.9, zorder=3 if mech else 2)
        omitted += [f"{dshort(d)} {y} (n={len([t for t in by[y] if dept[t] == d])})"
                    for y, v in zip(YEARS, ys) if v != v]
        lines.append(f"- {dshort(d)}: " + ", ".join("-" if v != v else f"{v:.3f}" for v in ys))
    if omitted:
        a2.text(0.02, 0.02, "not shown (< 5 theses):\n" + "; ".join(omitted), transform=a2.transAxes, fontsize=5.2,
                color=MUTED, va="bottom")
    a2.set_xticks(x, YEARS, fontsize=6); a2.set_xlim(-0.25, 2.25); a2.set_ylim(0, 0.26)
    a2.set_ylabel("mean overlap $\\bar J$", fontsize=6.3, labelpad=1)
    a2.grid(axis="y", color="#e1e0d9", lw=0.5); a2.set_axisbelow(True); a2.tick_params(length=0, labelsize=6)
    a2.spines["left"].set_visible(False)
    a2.set_title("(b) Overlap within a cohort", fontsize=7, loc="left", color=INK)
    h = [plt.Line2D([], [], color=dcol[d], marker=marks[i], lw=1.2, ms=3.4, label=dshort(d)) for i, d in enumerate(order)]
    akey.legend(handles=h, fontsize=5.4, frameon=False, loc="center left", bbox_to_anchor=(-0.45, 0.5),
                handlelength=1.6, borderaxespad=0, labelspacing=0.6)
    # (c) mean Jaccard between and within departments
    M = np.zeros((len(order), len(order)))
    for i, da in enumerate(order):
        A = [t for t in th if dept[t] == da]
        for j, db in enumerate(order):
            B = [t for t in th if dept[t] == db]
            ps = list(combinations(A, 2)) if i == j else [(a, b) for a in A for b in B]
            M[i, j] = sum(jaccard(P[a], P[b]) for a, b in ps) / len(ps)
    from matplotlib.colors import BoundaryNorm, ListedColormap
    seq = ["#f0efec", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95"]
    bounds = [0, 0.02, 0.04, 0.06, 0.09, 0.12, 0.18, 0.25]
    norm = BoundaryNorm(bounds, len(seq))
    a3.imshow(M, cmap=ListedColormap(seq), norm=norm)
    for i in range(len(order)):
        for j in range(len(order)):
            c = seq[int(norm(M[i, j]))]
            r, g_, b = (int(c[k:k + 2], 16) / 255 for k in (1, 3, 5))
            a3.text(j, i, f"{M[i, j]:.2f}".lstrip("0"), ha="center", va="center", fontsize=5.2,
                    color="#ffffff" if 0.2126 * r + 0.7152 * g_ + 0.0722 * b < 0.5 else INK)
    ab = [dshort(d) for d in order]
    a3.set_xticks(range(len(order)), ab, rotation=50, ha="right", fontsize=5.6)
    a3.set_yticks(range(len(order)), ab, fontsize=5.8)
    a3.tick_params(length=0)
    for s in a3.spines.values():
        s.set_visible(False)
    a3.set_title("(c) Overlap between departments", fontsize=7, loc="left", color=INK)
    lines += ["", "mean Jaccard between departments (diagonal = within)", ""]
    lines += [f"- {dshort(d)}: " + ", ".join(f"{M[i, j]:.3f}" for j in range(len(order))) for i, d in enumerate(order)]
    fig.subplots_adjust(left=0.1, right=0.99, top=0.88, bottom=0.2)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig_connectedness_v3.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    lines.append("")


def fig_department_archetypes(th, nm, by, dept, lines, min_n=10, dominant=2 / 3):
    """Does each department stick to one combination? For each pair type and department: the department's most frequent
    pair (among pairs with corpus-wide lift > 1), plotted as % of the department's theses per cohort; filled marker = it
    is also the department's #1 pair in that cohort, hollow = another pair led. Plus the most frequent pair shared by
    several departments (no department >= `dominant`), as % of the whole cohort. Cohorts with < MIN_N theses omitted."""
    kinds = [("topics", "methods", "(a) Topic $\\times$ method"), ("topics", "triz", "(b) Topic $\\times$ TRIZ"),
             ("methods", "triz", "(c) Method $\\times$ TRIZ")]
    N = len(th)
    order = [d for d, _ in Counter(dept.values()).most_common()]
    dcol = {d: CAT[i] for i, d in enumerate(order)}
    marks = ["o", "s", "^", "D", "v", "P", "X"]
    x = np.arange(len(YEARS))

    def nice(dim, slug):
        return label_name(dim, slug, nm).replace("\\#", "#").replace("\\&", "&").replace(" (4 methods)", "")

    fig, axes = plt.subplots(1, 3, figsize=(7.16, 3.7), sharey=True)
    lines += ["## Fig. department archetypes", "",
              "per department: its most frequent pair (corpus-wide lift > 1); % of the department's theses per cohort; "
              "'#1' = also the department's most frequent pair in that cohort", ""]
    for ax, (a, b, title) in zip(axes, kinds):
        ca = Counter(v for t in th for v in folded(th[t], a))
        cb = Counter(v for t in th for v in folded(th[t], b))
        pairs = {t: {(u, v) for u in folded(th[t], a) for v in folded(th[t], b)} for t in th}
        cp = Counter(p for t in th for p in pairs[t])
        ok = {p for p, n in cp.items() if n * N / (ca[p[0]] * cb[p[1]]) > 1}
        for i, d in enumerate(order):
            ids = [t for t in th if dept[t] == d]
            c = Counter(p for t in ids for p in pairs[t] if p in ok)
            p = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            ys, firsts, txt = [], [], []
            for y in YEARS:
                iy = [t for t in ids if t in set(by[y])]
                if len(iy) < MIN_N:
                    ys.append(np.nan); firsts.append(False); txt.append(f"{y} n={len(iy)} -")
                    continue
                k = sum(1 for t in iy if p in pairs[t])
                cy = Counter(q for t in iy for q in pairs[t] if q in ok)
                top = max(cy.values()) if cy else 0
                ys.append(100 * k / len(iy)); firsts.append(k == top and k > 0)
                txt.append(f"{y} {k}/{len(iy)}{' #1' if k == top and k > 0 else ''}")
            ax.plot(x, ys, color=dcol[d], lw=2.2 if d.startswith("Mechanical") else 1.3, zorder=2, marker=marks[i],
                    ms=4.5, mfc=dcol[d], mec=dcol[d],
                    label=f"{dshort(d)}: {nice(a, p[0])} $\\times$ {nice(b, p[1])}")
            for xi, yv, f in zip(x, ys, firsts):
                if yv == yv:
                    ax.scatter(xi, yv, s=20, marker=marks[i], zorder=3, linewidths=1.0,
                               facecolors=dcol[d] if f else "#fcfcfb", edgecolors=dcol[d])
            for xi, yv, y in zip(x, ys, YEARS):  # small cohorts: print n so that the reader can discount the point
                n_y = sum(1 for t in ids if t in set(by[y]))
                if yv == yv and n_y < 10:
                    ax.annotate(f"n={n_y}", (xi, yv), xytext=(4, -1), textcoords="offset points", fontsize=4.8,
                                color=dcol[d], va="center")
            lines.append(f"- {a} x {b} | {dshort(d)}: {p[0]} + {p[1]} ({c[p]}/{len(ids)}): " + "; ".join(txt))
        # most frequent pair shared by several departments
        mixed = []
        for p in sorted(ok, key=lambda q: (-cp[q], q)):
            if cp[p] < min_n:
                break
            dc = Counter(dept[t] for t in th if p in pairs[t])
            if dc.most_common(1)[0][1] / cp[p] < dominant:
                mixed = [p, dc]
                break
        if mixed:
            p, dc = mixed
            ys = [100 * sum(1 for t in by[y] if p in pairs[t]) / len(by[y]) for y in YEARS]
            ax.plot(x, ys, color=INK2, lw=1.5, ls=(0, (3, 1.5)), marker="o", ms=4, mfc="#fcfcfb", mec=INK2,
                    label=f"shared: {nice(a, p[0])} $\\times$ {nice(b, p[1])}")
            lines.append(f"- {a} x {b} | several departments: {p[0]} + {p[1]} (n={cp[p]}; "
                         + ", ".join(f"{dshort(k)} {v}" for k, v in dc.most_common()) + "): "
                         + ", ".join(f"{y} {v:.1f}% of cohort" for y, v in zip(YEARS, ys)))
        ax.set_title(title, fontsize=7, loc="left", color=INK)
        ax.set_xticks(x, YEARS, fontsize=6); ax.set_xlim(-0.2, 2.2)
        ax.grid(axis="y", color="#e1e0d9", lw=0.5); ax.set_axisbelow(True); ax.tick_params(length=0, labelsize=6)
        ax.spines["left"].set_visible(False)
        ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.12), fontsize=4.9, frameon=False, handlelength=1.5,
                  borderaxespad=0, labelspacing=0.3)
    axes[0].set_ylabel("% of the department's theses", fontsize=6.3)
    axes[0].set_ylim(0, 70)
    key = [plt.Line2D([], [], ls="", marker="o", ms=4.5, mfc=INK2, mec=INK2, label="this pair is the department's #1 that year"),
           plt.Line2D([], [], ls="", marker="o", ms=4.5, mfc="#fcfcfb", mec=INK2, label="another pair led that year"),
           plt.Line2D([], [], color=INK2, lw=1.5, ls=(0, (3, 1.5)),
                      label="shared: most common pair spread over several departments (% of whole cohort)")]
    fig.legend(handles=key, loc="lower center", ncol=3, fontsize=6, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(left=0.06, right=0.99, top=0.93, bottom=0.42, wspace=0.2)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig_department_archetypes.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    lines.append("")


def trend_test(x: list, n: list, s: list) -> tuple:
    """Cochran-Armitage test for a linear trend in proportions x/n over ordered scores s -> (z, two-sided p)."""
    from scipy.stats import norm
    N = sum(n)
    p = sum(x) / N
    if p in (0, 1):
        return 0.0, 1.0
    sb = sum(a * b for a, b in zip(n, s)) / N
    T = sum(a * (b - sb) for a, b in zip(x, s))
    V = p * (1 - p) * (sum(a * b * b for a, b in zip(n, s)) - N * sb * sb)
    z = T / math.sqrt(V)
    return z, 2 * norm.sf(abs(z))


def rising_labels(th, nm, by, dept, lines, min_label=4, fdr=0.10):
    """Strongest rising label per department and dimension: Cochran-Armitage trend over the cohorts with >= MIN_N
    theses, among labels on >= min_label of the department's theses; Benjamini-Hochberg over all tests. Writes
    table5_rising_by_department.tex and fig_rising_labels.pdf|png."""
    order = [d for d, _ in Counter(dept.values()).most_common()]
    dims = ("topics", "methods", "triz")
    tests = []
    for d in order:
        co = {y: [t for t in by[y] if dept[t] == d] for y in YEARS}
        use = [i for i, y in enumerate(YEARS) if len(co[y]) >= MIN_N]
        for dim in dims:
            tot = Counter(v for y in YEARS for t in co[y] for v in folded(th[t], dim))
            for lab, k in sorted(tot.items()):
                if k < min_label:
                    continue
                x = [sum(1 for t in co[YEARS[i]] if lab in folded(th[t], dim)) for i in use]
                n = [len(co[YEARS[i]]) for i in use]
                z, p = trend_test(x, n, use)
                tests.append({"d": d, "dim": dim, "lab": lab, "z": z, "p": p, "x": x, "n": n, "use": use})
    m = len(tests)
    prev = 1.0
    for r, t in reversed(list(enumerate(sorted(tests, key=lambda t: t["p"]), 1))):
        prev = min(prev, t["p"] * m / r)
        t["q"] = prev
    best = {}
    for d in order:
        for dim in dims:
            c = [t for t in tests if t["d"] == d and t["dim"] == dim and t["z"] > 0]
            best[(d, dim)] = max(c, key=lambda t: (t["z"], t["lab"])) if c else None
    lines += ["## Rising labels per department (Cochran-Armitage trend, BH over all tests)", "",
              f"{m} tests (labels on >= {min_label} of the department's theses; cohorts with n >= {MIN_N}); "
              f"** = BH q < {fdr}, * = p < 0.05", ""]

    def mark(t):
        return "**" if t["q"] < fdr else ("*" if t["p"] < 0.05 else "")

    def shares(t):
        out = []
        for i, y in enumerate(YEARS):
            out.append(f"{100 * t['x'][t['use'].index(i)] / t['n'][t['use'].index(i)]:.0f}" if i in t["use"] else "--")
        return out

    def name(dim, slug):
        return label_name(dim, slug, nm)

    rows = []
    for d in order:
        cells = []
        for dim in dims:
            t = best[(d, dim)]
            if t is None:
                cells.append("--")
                continue
            cells.append(f"{name(dim, t['lab'])}{mark(t)} \\newline {' / '.join(shares(t))}")
            lines.append(f"- {dshort(d)} {dim}: {t['lab']} z={t['z']:.2f} p={t['p']:.4f} q={t['q']:.3f} "
                         + " ".join(f"{YEARS[u]}:{a}/{b}" for a, b, u in zip(t["x"], t["n"], t["use"])))
        rows.append(f"{tex(dshort(d))} & " + " & ".join(cells) + r" \\")
    sig = [t for t in tests if t["q"] < fdr]
    lines += ["", "all tests with BH q < 0.10: " + "; ".join(
        f"{dshort(t['d'])} {t['dim']} {t['lab']} z={t['z']:.2f} q={t['q']:.3f}" for t in sig), ""]
    col = r">{\raggedright\arraybackslash}p{0.27\textwidth}"
    body = [r"\begin{table*}[t]", r"\centering",
            r"\caption{Strongest rising label per department and dimension (\% of the department's theses in 2013 / 2014 / "
            r"2015; -- = fewer than 5 theses). Trend test: Cochran--Armitage over the cohorts; * $p<0.05$; ** also significant "
            r"after false-discovery-rate correction over all " + str(m) + r" tests ($q<0.10$).}",
            r"\label{tab:rising}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
            r"\begin{tabular}{l " + f"{col} {col} {col}" + "}", r"\hline",
            r"department & topic & method & TRIZ principle \\", r"\hline", *rows, r"\hline", r"\end{tabular}", r"\end{table*}"]
    (OUT / "table5_rising_by_department.tex").write_text("\n".join(body) + "\n", encoding="utf-8")
    # figure: one small panel per department, one line per dimension (its strongest riser)
    dcol = {"topics": CAT[0], "methods": CAT[1], "triz": CAT[2]}
    dmark = {"topics": "o", "methods": "s", "triz": "^"}
    dname = {"topics": "topic", "methods": "method", "triz": "TRIZ"}
    fig, axes = plt.subplots(2, 4, figsize=(7.16, 4.3), sharey=True)
    axes = axes.ravel()
    xs = np.arange(len(YEARS))
    for ax, d in zip(axes, order):
        for dim in dims:
            t = best[(d, dim)]
            if t is None:
                continue
            ys = [np.nan] * len(YEARS)
            for a, b, u in zip(t["x"], t["n"], t["use"]):
                ys[u] = 100 * a / b
            nice = name(dim, t["lab"]).replace("\\#", "#").replace("\\&", "&").replace(" (4 methods)", "")
            ax.plot(xs, ys, color=dcol[dim], lw=2 if t["q"] < fdr else 1.4, ls="-" if t["p"] < 0.05 else (0, (3, 1.5)),
                    marker=dmark[dim], ms=4, mec="#fcfcfb", mew=0.6, label=nice + mark(t))
        n_all = [sum(1 for t in by[y] if dept[t] == d) for y in YEARS]
        ax.set_title(f"{dshort(d)}  (n = {' / '.join(map(str, n_all))})", fontsize=6.6, loc="left", color=INK)
        ax.set_xticks(xs, [f"'{y[2:]}" for y in YEARS], fontsize=6)
        ax.set_xlim(-0.25, 2.25); ax.set_ylim(0, 85)
        ax.grid(axis="y", color="#e1e0d9", lw=0.5); ax.set_axisbelow(True); ax.tick_params(length=0, labelsize=6)
        ax.spines["left"].set_visible(False)
        ax.legend(loc="upper left", fontsize=5.0, frameon=False, handlelength=1.6, borderaxespad=0.1, labelspacing=0.25)
    for ax in (axes[0], axes[4]):
        ax.set_ylabel("% of the department's theses", fontsize=6.2)
    key = axes[-1]
    key.set_axis_off()
    h = [plt.Line2D([], [], color=dcol[dm], marker=dmark[dm], lw=1.6, ms=4, label=f"{dname[dm]} (strongest riser)")
         for dm in dims]
    h += [plt.Line2D([], [], color=INK2, lw=2, label="solid: p < 0.05;  ** also FDR q < 0.10"),
          plt.Line2D([], [], color=INK2, lw=1.4, ls=(0, (3, 1.5)), label="dashed: not significant"),
          plt.Line2D([], [], ls="", label="cohorts with < 5 theses omitted")]
    key.legend(handles=h, loc="center left", fontsize=6, frameon=False, handlelength=2.2, labelspacing=0.6)
    fig.tight_layout(h_pad=1.2, w_pad=0.6)
    save(fig, "fig_rising_labels")
    lines.append("")


def fig_label_graph(th, nm, dept, lines, k=5, n_labels=3):
    """The whole knowledge base as one thesis-label graph. Theses are placed by label similarity only (seeded spring layout of
    the k-nearest-neighbour graph, pooled Jaccard) and coloured by department; each label hub sits at the mean position of its theses (size = number
    of theses); thin grey lines are thesis-label links. Department is never used for the layout, so department regions
    that appear are recovered from the labels. Also reports the share of each thesis's k most similar theses that
    belong to its own department, against the chance level."""
    ids = sorted(th)
    idx = {t: i for i, t in enumerate(ids)}
    P = {t: pooled(th[t]) for t in ids}
    n = len(ids)
    S = np.eye(n)
    for a, b in combinations(ids, 2):
        S[idx[a], idx[b]] = S[idx[b], idx[a]] = jaccard(P[a], P[b])
    # each thesis's k most similar theses (label overlap only; ties by id) -> layout graph + department agreement
    order = [d for d, _ in Counter(dept.values()).most_common()]
    same = Counter(); cnt = Counter(dept[t] for t in ids)
    knn = set()
    for t in ids:
        nb = sorted((u for u in ids if u != t), key=lambda u: (-S[idx[t], idx[u]], u))[:k]
        same[dept[t]] += sum(dept[u] == dept[t] for u in nb) / k
        knn |= {tuple(sorted((idx[t], idx[u]))) for u in nb}
    from paper_style import layout
    pos = layout(n, np.array(sorted(knn)), iters=600, seed=20261031)
    chance = sum(c / n * (c - 1) / (n - 1) for c in cnt.values())
    overall = sum(same.values()) / n
    # hubs
    labs = sorted({lab for t in ids for lab in P[t]})
    members = {lab: [t for t in ids if lab in P[t]] for lab in labs}
    hpos = {lab: pos[[idx[t] for t in members[lab]]].mean(axis=0) for lab in labs}
    dcol = {d: CAT[i] for i, d in enumerate(order)}
    shape = {"t": "o", "m": "s", "z": "^"}
    fig, ax = plt.subplots(figsize=(7.16, 3.9))
    from matplotlib.collections import LineCollection
    seg = [(pos[idx[t]], hpos[lab]) for lab in labs for t in members[lab]]
    ax.add_collection(LineCollection(seg, colors="#b9b8b2", linewidths=0.2, alpha=0.18, zorder=1))
    for d in order:
        js = [idx[t] for t in ids if dept[t] == d]
        ax.scatter(pos[js, 0], pos[js, 1], s=7, c=dcol[d], linewidths=0, alpha=0.9, zorder=2)
    for lab in labs:
        ax.scatter(*hpos[lab], s=8 + 0.9 * len(members[lab]), marker=shape[lab[0]], facecolors="#fcfcfb",
                   edgecolors=INK2, linewidths=0.7, zorder=3)
    # label the n_labels largest hubs per dimension (greedy collision-free placement with leader lines)
    dimkey = {"t": "topics", "m": "methods", "z": "triz"}
    big = [lab for p_ in "tmz" for lab in sorted((l for l in labs if l[0] == p_), key=lambda l: -len(members[l]))[:n_labels]]
    from paper_style import place_labels
    ax.set_axis_off()
    ax.autoscale_view()
    place_labels(fig, ax, [(hpos[lab], label_name(dimkey[lab[0]], lab[2:], nm).replace("\\#", "#").replace("\\&", "&")
                            .replace(" (4 methods)", "")) for lab in big])
    hd = [plt.Line2D([], [], ls="", marker="o", ms=4, mfc=dcol[d], mec=dcol[d],
                     label=f"{dshort(d)} ({cnt[d]})") for d in order]
    hh = [plt.Line2D([], [], ls="", marker=shape[p_], ms=5, mfc="#fcfcfb", mec=INK2, label=f"{nm_} label")
          for p_, nm_ in (("t", "topic"), ("m", "method"), ("z", "TRIZ"))]
    l1 = ax.legend(handles=hd, title="thesis, by department", title_fontsize=6, fontsize=5.8, frameon=False,
                   loc="upper left", bbox_to_anchor=(1.0, 1.0), handletextpad=0.2, labelspacing=0.3)
    ax.add_artist(l1)
    ax.legend(handles=hh, title="label hub (size = theses)", title_fontsize=6, fontsize=5.8, frameon=False,
              loc="lower left", bbox_to_anchor=(1.0, 0.0), handletextpad=0.2, labelspacing=0.3)
    fig.subplots_adjust(left=0.01, right=0.83, top=0.99, bottom=0.01)
    save(fig, "fig_label_graph_v2")
    lines += ["## Fig. label graph v2", "",
              f"layout: seeded spring layout of the {k}-nearest-neighbour graph ({n} theses, {len(knn)} links; label overlap only), hubs at the mean position of their theses; "
              f"{len(labs)} label hubs, {len(seg)} thesis-label links", "",
              f"share of each thesis's {k} most similar theses (label overlap only) in its own department: "
              f"{overall:.3f} (chance {chance:.3f})", ""]
    lines += [f"- {dshort(d)}: {same[d] / cnt[d]:.3f} (chance {(cnt[d] - 1) / (n - 1):.3f})" for d in order]
    # how faithful is the layout? (what plot distance does and does not mean; also used by fig_label_graph_cohorts)
    from scipy.stats import spearmanr
    iu = np.triu_indices(n, 1)
    lab_nb = {i: set(sorted((j for j in range(n) if j != i), key=lambda j: (-S[i, j], ids[j]))[:k]) for i in range(n)}

    def faith(p_):
        D = np.linalg.norm(p_[:, None, :] - p_[None, :, :], axis=2)
        near = [np.argsort(D[i], kind="stable")[1:k + 1] for i in range(n)]
        return (D, spearmanr(D[iu], (1 - S)[iu]).correlation,
                np.mean([len(set(near[i]) & lab_nb[i]) / k for i in range(n)]),
                np.mean([S[i, j] for i in range(n) for j in near[i]]))
    D0, rho0, pres0, near0 = faith(pos)
    lines += ["", "layout faithfulness (plot distance has no units; only neighbourhoods are meaningful):",
              f"- mean Jaccard with the {k} nearest theses in the plot: {near0:.3f} (all pairs: {S[iu].mean():.3f})",
              f"- Spearman rho, plot distance vs 1 - Jaccard over all pairs: {rho0:.3f}",
              f"- share of each thesis's {k} label-nearest theses among its {k} plot-nearest: {pres0:.3f} "
              f"(random {k / (n - 1):.3f})"]
    for sd in (1, 2, 3):
        Ds, rho_s, pres_s, _ = faith(layout(n, np.array(sorted(knn)), iters=600, seed=sd))
        same10 = np.mean([len(set(np.argsort(Ds[i], kind="stable")[1:11]) & set(np.argsort(D0[i], kind="stable")[1:11]))
                          / 10 for i in range(n)])
        lines.append(f"- other seed {sd}: rho {rho_s:.3f}, preservation {pres_s:.3f}; vs main layout: distance rank "
                     f"correlation {spearmanr(Ds[iu], D0[iu]).correlation:.3f}, plot-nearest-10 overlap {same10:.3f}")
    lines.append("")


def fig_label_graph_cohorts(th, nm, by, dept, lines, k=5, n_labels=3, compact=False):
    """The label graph split by cohort: one panel per academic year on the SAME whole-corpus layout as fig_label_graph
    (seeded spring layout of the k-nearest-neighbour graph), so positions are comparable across panels. Each panel shows
    only that cohort's theses and their thesis-label links; hubs keep their whole-corpus position, sized by the cohort's
    count (hubs unused in the cohort are not drawn). Panel titles give the within-cohort share of each thesis's k most
    similar theses (same cohort only) that are in its own department, and the chance level.
    compact=True writes fig_label_graph_cohorts_compact (no per-panel label lists, shorter canvas, numbers not
    repeated in numbers_tables_v2.md)."""
    from matplotlib.collections import LineCollection
    from paper_style import layout
    ids = sorted(th)
    idx = {t: i for i, t in enumerate(ids)}
    P = {t: pooled(th[t]) for t in ids}
    n = len(ids)
    S = np.eye(n)
    for a, b in combinations(ids, 2):
        S[idx[a], idx[b]] = S[idx[b], idx[a]] = jaccard(P[a], P[b])
    knn = set()
    for t in ids:  # identical construction to fig_label_graph -> identical positions
        nb = sorted((u for u in ids if u != t), key=lambda u: (-S[idx[t], idx[u]], u))[:k]
        knn |= {tuple(sorted((idx[t], idx[u]))) for u in nb}
    pos = layout(n, np.array(sorted(knn)), iters=600, seed=20261031)
    labs = sorted({lab for t in ids for lab in P[t]})
    hpos = {lab: pos[[idx[t] for t in ids if lab in P[t]]].mean(axis=0) for lab in labs}
    order = [d for d, _ in Counter(dept.values()).most_common()]
    dcol = {d: CAT[i] for i, d in enumerate(order)}
    shape = {"t": "o", "m": "s", "z": "^"}
    dimkey = {"t": "topics", "m": "methods", "z": "triz"}
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.6 if compact else 3.25))
    pad = 0.04
    xlim = (pos[:, 0].min() - pad, pos[:, 0].max() + pad)
    ylim = (pos[:, 1].min() - pad, pos[:, 1].max() + pad)
    lines += ["## Fig. label graph by cohort", "",
              "same layout as fig_label_graph_v2; per cohort: theses, links, hub sizes; within-cohort same-department share "
              f"of each thesis's {k} most similar theses (same cohort)", ""]
    for ax, y in zip(axes, YEARS):
        cur = by[y]
        mem = {lab: [t for t in cur if lab in P[t]] for lab in labs}
        seg = [(pos[idx[t]], hpos[lab]) for lab in labs for t in mem[lab]]
        ax.add_collection(LineCollection(seg, colors="#b9b8b2", linewidths=0.2, alpha=0.25, zorder=1))
        ax.scatter(pos[:, 0], pos[:, 1], s=3, c="#ecebe6", linewidths=0, zorder=0)  # the other cohorts, as a faint map
        for d in order:
            js = [idx[t] for t in cur if dept[t] == d]
            ax.scatter(pos[js, 0], pos[js, 1], s=7, c=dcol[d], linewidths=0, alpha=0.95, zorder=2)
        for lab in labs:
            if mem[lab]:
                ax.scatter(*hpos[lab], s=6 + 2.6 * len(mem[lab]) * 100 / len(cur) * 0.6, marker=shape[lab[0]],
                           facecolors="#fcfcfb", edgecolors=INK2, linewidths=0.6, zorder=3)
        # within-cohort department agreement of nearest neighbours
        same = 0.0
        for t in cur:
            nb = sorted((u for u in cur if u != t), key=lambda u: (-S[idx[t], idx[u]], u))[:k]
            same += sum(dept[u] == dept[t] for u in nb) / k
        cnt = Counter(dept[t] for t in cur)
        m = len(cur)
        chance = sum(c / m * (c - 1) / (m - 1) for c in cnt.values())
        # the largest label of each dimension in this cohort (topic, method, TRIZ), listed with its hub shape
        top = [max((l for l in labs if l[0] == p_ and mem[l]), key=lambda l: (len(mem[l]), l)) for p_ in "tmz"]
        names_ = [label_name(dimkey[l[0]], l[2:], nm).replace("\\#", "#").replace("\\&", "&").replace(" (4 methods)", "")
                  for l in top]
        ax.set_title(f"{y}  (n = {m})", fontsize=7, color=INK)
        key = [plt.Line2D([], [], ls="", marker=shape[l[0]], ms=4.5, mfc="#fcfcfb", mec=INK, mew=1.0,
                          label=f"{s_}  {100 * len(mem[l]) / m:.0f}%") for s_, l in zip(names_, top)]
        if not compact:
            ax.legend(handles=key, loc="upper center", bbox_to_anchor=(0.5, -0.01), fontsize=5.6, frameon=False,
                      title="largest label per dimension (bold outline)", title_fontsize=5.6, handletextpad=0.3,
                      labelspacing=0.3, borderaxespad=0)
        for l in top:  # outline the named hubs
            ax.scatter(*hpos[l], s=6 + 1.56 * len(mem[l]) * 100 / m, marker=shape[l[0]], facecolors="none",
                       edgecolors=INK, linewidths=1.1, zorder=4)
        ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_axis_off()
        lines.append(f"- {y}: n={m}, same-department neighbours {same / m:.3f} (chance {chance:.3f}); largest hubs "
                     + ", ".join(f"{l} {len(mem[l])}/{m}" for l in top))
    hd = [plt.Line2D([], [], ls="", marker="o", ms=4, mfc=dcol[d], mec=dcol[d], label=dshort(d)) for d in order]
    hh = [plt.Line2D([], [], ls="", marker=shape[p_], ms=5, mfc="#fcfcfb", mec=INK2, label=f"{lab_} label")
          for p_, lab_ in (("t", "topic"), ("m", "method"), ("z", "TRIZ"))]
    hh.append(plt.Line2D([], [], ls="", marker="o", ms=3, mfc="#ecebe6", mec="#ecebe6", label="other cohorts"))
    fig.legend(handles=hd + hh, loc="lower center", ncol=11, fontsize=5.6, frameon=False, handletextpad=0.15,
               columnspacing=0.7, bbox_to_anchor=(0.5, 0.0))
    if compact:
        fig.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.09, wspace=0.04)
        save(fig, "fig_label_graph_cohorts_compact")
        return
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.23, wspace=0.04)
    save(fig, "fig_label_graph_cohorts")
    lines.append("")


def main() -> int:
    g = load_graph()
    th, nm = g["theses"], names()
    meta = {str(fm["id"]): (ce_year(fm), str(fm.get("department"))) for _, fm, _, _ in iter_theses()}
    by = {y: sorted(t for t in th if meta[t][0] == y) for y in YEARS}
    conn = {r["id"]: r for r in csv.DictReader(l for l in (_RO / "connectedness.csv").open(encoding="utf-8")
                                               if not l.startswith("#"))}
    lines = [f"# Paper numbers - tables v2 (generated {now()} by paper_tables_v2.py; corpus_version {g.get('corpus_version')}; "
             f"N = {len(th)})", ""]
    table1(th, nm, by, lines)
    table2(th, nm, by, lines)
    table3(th, nm, meta, by, lines)
    table4(th, meta, by, conn, lines)
    fig_example(th, nm, conn, lines)
    fig_archetype_trends(th, nm, by, {t: meta[t][1] for t in th}, lines)
    fig_connectedness(th, by, {t: meta[t][1] for t in th}, conn, lines)
    fig_department_archetypes(th, nm, by, {t: meta[t][1] for t in th}, lines)
    rising_labels(th, nm, by, {t: meta[t][1] for t in th}, lines)
    fig_label_graph(th, nm, {t: meta[t][1] for t in th}, lines)
    fig_label_graph_cohorts(th, nm, by, {t: meta[t][1] for t in th}, lines)
    fig_label_graph_cohorts(th, nm, by, {t: meta[t][1] for t in th}, [], compact=True)
    (OUT / "numbers_tables_v2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote paper/: table1-4 *_by_year/_by_cohort .tex, fig_relatedness_example, numbers_tables_v2.md "
          f"(N={len(th)}, corpus_version {g.get('corpus_version')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

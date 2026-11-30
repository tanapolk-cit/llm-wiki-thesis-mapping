"""reproduce_all.py - re-run every analysis from the released data and check the results.

1. Deletes results/reproduced/ and runs the analysis scripts in order (same interpreter).
2. File checks: each regenerated result file must equal the committed one in results/ or reliability/
   (ignoring only the line that records when and where it was generated).
3. Paper checks: each number quoted in the paper text is compared with the regenerated value. A number PASSES if
   it equals the regenerated value rounded to the precision the paper prints (half a unit of the last printed
   digit); numbers the paper gives as "about" allow 10%.
Prints one PASS/FAIL line per check (ASCII only), writes results/reproduced/check_report.md, and exits 1 on any FAIL.

Usage (from the repository root):  python scripts/reproduce_all.py
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
OUT = ROOT / "results" / "reproduced"
RES = ROOT / "results"
REL = ROOT / "reliability"

STEPS = ["connectedness.py", "metadata_completeness.py", "archetype_significance.py", "dept_neighbours.py",
         "dept_strength.py", "paper_figures_v2.py", "paper_tables_v2.py", "consistency.py", "score_expert_review.py",
         "paper_extras.py"]
DEPTS = ["Mechanical", "Electronics", "IPTM", "Civil & Env.", "Industrial", "Electrical", "Welding"]

results: list[tuple[str, str, str, str, bool]] = []  # (group, check, paper/committed, reproduced, ok)


def run_all() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="ascii:replace", PYTHONUTF8="1")
    for s in STEPS:
        p = subprocess.run([sys.executable, s], cwd=SCRIPTS, env=env, capture_output=True, text=True,
                           encoding="ascii", errors="replace")
        print(f"[run] {s:28s} exit {p.returncode}")
        if p.returncode != 0:
            print(p.stdout[-2000:], p.stderr[-2000:])
            sys.exit(2)


# ------------------------------------------------------------------ helpers
def text(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def body_without(t: str, pattern: str) -> str:
    return "\n".join(ln for ln in t.splitlines() if not re.search(pattern, ln)).strip()


def section(t: str, head: str) -> str:
    m = re.search(r"^## " + re.escape(head) + r".*?$(.*?)(?=^## |\Z)", t, re.S | re.M)
    assert m, f"section not found: {head}"
    return m.group(1)


def num(pattern: str, t: str, group: int = 1) -> float:
    m = re.search(pattern, t, re.M)
    assert m, f"pattern not found: {pattern}"
    return float(m.group(group))


def file_check(name: str, committed: Path, reproduced: Path, ignore: str = r"^\s*$") -> None:
    a = body_without(text(committed), ignore)
    b = body_without(text(reproduced), ignore)
    ok = a == b
    results.append(("file", name, committed.relative_to(ROOT).as_posix(), reproduced.relative_to(ROOT).as_posix(), ok))


def paper(group: str, name: str, paper_value: str, value: float, about: bool = False) -> None:
    pv = float(paper_value.replace(",", ""))
    if about:
        ok = abs(value - pv) <= 0.10 * abs(pv)
    else:
        dec = len(paper_value.split(".")[1]) if "." in paper_value else 0
        ok = abs(value - pv) <= 0.5 * 10 ** (-dec) + 1e-9
    results.append((group, name, paper_value, f"{value:g}", ok))


def flag(group: str, name: str, claim: str, ok: bool, shown: str) -> None:
    results.append((group, name, claim, shown, ok))


# ------------------------------------------------------------------ checks
def checks() -> None:
    # 1. regenerated files equal the committed ones
    gen = r"generated|Generated|^# corpus_version=|^Source: "
    file_check("archetype_significance.csv", RES / "archetype_significance.csv", OUT / "archetype_significance.csv")
    file_check("dept_strength.csv", RES / "dept_strength.csv", OUT / "dept_strength.csv")
    file_check("connectedness.csv", RES / "connectedness.csv", OUT / "connectedness.csv")
    file_check("numbers_v2.md (Fig. 2-3, cohort tests)", RES / "numbers_v2.md", OUT / "numbers_v2.md", gen)
    file_check("numbers_tables_v2.md (Tables, Fig. 1, Fig. 4)", RES / "numbers_tables_v2.md", OUT / "numbers_tables_v2.md", gen)
    rev = text(RES / "numbers_revision.md")
    for head, src in (("N1", OUT / "numbers_revision.md"), ("N2", OUT / "numbers_revision.md"),
                      ("N3", OUT / "numbers_revision.md"), ("N4", OUT / "numbers_revision_N4.md")):
        a = section(rev, head).strip()
        b = section(text(src), head).strip()
        results.append(("file", f"numbers_revision.md {head}", "results/numbers_revision.md",
                        src.relative_to(ROOT).as_posix(), a == b))
    file_check("expert_review_scores.md", REL / "expert_review" / "expert_review_scores.md",
               OUT / "expert_review_scores.md", gen)
    ck = text(REL / "consistency" / "checks_report.md")
    rs = text(REL / "consistency" / "report_sonnet.md")
    co = text(OUT / "consistency.md")
    for dim in ("topics", "methods", "triz"):
        a = re.search(rf"^\| {dim} \| ([\d.]+) \| ([\d.]+%) \| ([\d.]+) \|", ck, re.M).groups()
        b = re.search(rf"^\| Codex p3 vs Codex p4 \(same.*?\| 50 \| {dim} \| ([\d.]+) \| ([\d.]+%) \| ([\d.]+) \|", co, re.M).groups()
        results.append(("file", f"checks_report.md (b) p3 vs p4 {dim}", " / ".join(a), " / ".join(b), a == b))
        a = re.search(rf"^\| sonnet vs Codex p3 .*?\| 50 \| {dim} \| ([\d.]+) \| ([\d.]+%) \| ([\d.]+) \|", rs, re.M).groups()
        b = re.search(rf"^\| claude-sonnet-5-5 vs Codex p3 .*?\| 50 \| {dim} \| ([\d.]+) \| ([\d.]+%) \| ([\d.]+) \|", co, re.M).groups()
        results.append(("file", f"report_sonnet.md sonnet vs p3 {dim}", " / ".join(a), " / ".join(b), a == b))
    a = re.search(r"agreement ([\d.]+%), kappa ([\d.]+); 'yes' rate sonnet ([\d.]+%), p3 ([\d.]+%)", rs).groups()
    b = re.search(r"agreement ([\d.]+%), kappa ([\d.]+); 'yes' rate second model ([\d.]+%), p3 ([\d.]+%)", co).groups()
    results.append(("file", "report_sonnet.md TRIZ applicability", " / ".join(a), " / ".join(b), a == b))
    # the codebook hash written at lock time
    sys.path.insert(0, str(SCRIPTS))
    from data_io import CODEBOOK_DIR, codebook_sha256, load_graph, read_rows  # noqa: E402
    locked = text(ROOT / "codebook" / "LOCKED").split()[0]
    h = codebook_sha256(CODEBOOK_DIR)
    results.append(("file", "codebook sha256 = codebook/LOCKED", locked[:16], h[:16], h == locked))
    # the label graph holds exactly the released labels
    g = load_graph()["theses"]
    lab = {}
    for r in read_rows(ROOT / "data" / "labels.csv"):
        if r["label"] != "none":
            lab.setdefault(r["id"], {"topics": set(), "methods": set(), "triz": set()})[r["dimension"]].add(r["label"])
    same = all({d: set(x for x in g[t][d] if x != "none") for d in ("topics", "methods", "triz")}
               == lab.get(t, {"topics": set(), "methods": set(), "triz": set()}) for t in g)
    results.append(("file", "label_graph.json = labels.csv", f"{len(g)} theses", f"{len(lab)} with labels", same))

    # 2. numbers in the paper text
    ex = json.loads(text(OUT / "paper_extras.json"))
    n4 = section(text(OUT / "numbers_revision_N4.md"), "N4")
    er = text(OUT / "expert_review_scores.md")
    v2 = text(OUT / "numbers_v2.md")
    t2 = text(OUT / "numbers_tables_v2.md")
    nr = text(OUT / "numbers_revision.md")
    G = "Validation"
    paper(G, "theses with legacy Thai font encodings", "84", ex["legacy"])
    paper(G, "  as % of 468", "18", 100 * ex["legacy"] / ex["N"])
    paper(G, "keywords not extracted (%)", "38", num(r"^\| keywords \| \d+ \| ([\d.]+) \|", n4))
    paper(G, "English title not extracted (%)", "12", num(r"^\| title_en \| \d+ \| ([\d.]+) \|", n4))
    paper(G, "evidence quotes", "3442", ex["quotes"])
    paper(G, "near-verbatim quotes", "16", ex["quotes_near_verbatim"])
    for dim, v in (("topics", "0.84"), ("methods", "0.96"), ("triz", "0.76")):
        paper(G, f"kappa re-run {dim}", v, num(rf"^\| Codex p3 vs Codex p4 \(same.*?\| {dim} \| ([\d.]+) \|", co))
    for dim, v in (("topics", "0.78"), ("methods", "0.89"), ("triz", "0.58")):
        paper(G, f"kappa second model {dim}", v, num(rf"^\| claude-sonnet-5-5 vs Codex p3 .*?\| {dim} \| ([\d.]+) \|", co))
    paper(G, "theses where only the original model applied TRIZ", "8", num(r"of which (\d+) are 'p3 applies", co))
    paper(G, "expert: topic labels correct (%)", "92", num(r"^\| Topics \| \d+/\d+ = (\d+)%", er))
    paper(G, "expert: method labels correct (%)", "91", num(r"^\| Methods \| \d+/\d+ = (\d+)%", er))
    paper(G, "expert: TRIZ applicable agreement (of 40)", "31", num(r"TRIZ applicable: agreement \| (\d+)/40", er))
    paper(G, "expert: >=1 shared principle (k)", "16", num(r"shared principle \| (\d+)/(\d+)", er))
    paper(G, "expert: >=1 shared principle (n)", "30", num(r"shared principle \| (\d+)/(\d+)", er, 2))
    paper(G, "expert audit keeps labels (of 75)", "51", num(r"Final decisions: keep (\d+)", er))

    G = "Table I (departments)"
    t3 = section(t2, "Table III v2")
    paper_tab = {"Mechanical": ("13 85 39", "38 32 51"), "Electronics": ("27 84 25", "22 19 16"),
                 "IPTM": ("16 14 31", "31 36 19"), "Civil & Env.": ("7 27 5", "43 37 60"),
                 "Industrial": ("5 17 14", "40 47 36"), "Electrical": ("9 20 1", "56 55 --"),
                 "Welding": ("4 19 6", "-- 42 50")}
    for d, (ns, ps) in paper_tab.items():
        for y, n, p in zip(("2013", "2014", "2015"), ns.split(), ps.split()):
            paper(G, f"{d} {y} n", n, num(rf"^- {re.escape(d)} {y}: n=(\d+)", t3))
            if p != "--":
                paper(G, f"{d} {y} top topic %", p, num(rf"^- {re.escape(d)} {y}: n=\d+, top topic \S+ ([\d.]+)%", t3))
            else:
                flag(G, f"{d} {y} not reported (n<5)", "--", "n<5" if num(rf"^- {re.escape(d)} {y}: n=(\d+)", t3) < 5
                     else "reported", num(rf"^- {re.escape(d)} {y}: n=(\d+)", t3) < 5)
    tot = sum(num(rf"^- {re.escape(d)} 2013: n=(\d+)", t3) for d in DEPTS)
    paper(G, "cohort 2013 total", "81", tot)
    paper(G, "cohort 2014 total", "266", sum(num(rf"^- {re.escape(d)} 2014: n=(\d+)", t3) for d in DEPTS))
    paper(G, "cohort 2015 total", "121", sum(num(rf"^- {re.escape(d)} 2015: n=(\d+)", t3) for d in DEPTS))

    G = "Table II (labels)"
    t1 = section(t2, "Table I v2")
    paper_t1 = {"topics engineering-technical-education": "19 18 7", "topics industrial-equipment-production": "1 11 21",
                "topics electric-power-energy": "9 6 6", "topics household-personal-products": "1 6 9",
                "topics electronics-instrumentation": "9 6 3", "methods sensing-and-data-acquisition": "26 18 14",
                "methods mechanical-design-and-prototyping": "15 17 17", "methods embedded-machine-automation": "20 15 17",
                "methods mechanical-property-testing": "4 17 14", "methods survey-and-user-evaluation": "10 13 16",
                "triz 1": "38 28 29", "triz 35": "10 24 27", "triz 15": "22 18 17", "triz 23": "15 17 14",
                "triz 5": "19 13 16"}
    for k, vals in paper_t1.items():
        for y, p in zip(("2013", "2014", "2015"), vals.split()):
            paper(G, f"{k} {y}", p, num(rf"^- {re.escape(k)}: .*?{y} ([\d.]+)%", t1))

    G = "Department profile and graph (Fig. 1)"
    for d, v in (("topics", "35"), ("methods", "40"), ("triz", "34")):
        paper(G, f"distinct {d} labels", v, ex["distinct"][d])
    for d, v in (("topics", "1.32"), ("methods", "2.90"), ("triz", "2.13")):
        paper(G, f"{d} labels per thesis", v, ex["per_thesis"][d])
    paper(G, "label hubs", "109", ex["hubs"])
    paper(G, "thesis-label edges", "2974", ex["edges"])
    n2 = section(nr, "N2")
    paper(G, "same-department share of 5 nearest (%)", "62", 100 * num(r"^\| all \| ([\d.]+) \|", n2))
    paper(G, "  chance (%)", "21", 100 * num(r"^\| all \| [\d.]+ \| ([\d.]+) \|", n2))
    paper(G, "  method + TRIZ labels only (%)", "59", 100 * num(r"^\| no_topics \| ([\d.]+) \|", n2))
    lg = section(t2, "Fig. label graph by cohort")
    for y, v in (("2013", "47"), ("2014", "62"), ("2015", "54")):
        paper(G, f"  cohort {y} (%)", v, 100 * num(rf"^- {y}: n=\d+, same-department neighbours ([\d.]+)", lg))
    ch = [100 * num(rf"^- {y}: n=\d+, same-department neighbours [\d.]+ \(chance ([\d.]+)\)", lg) for y in ("2013", "2014", "2015")]
    paper(G, "  cohort chance, lowest (%)", "19", min(ch))
    paper(G, "  cohort chance, highest (%)", "23", max(ch))
    paper(G, "Welding share of corpus (%)", "6", 100 * num(r"^\| Welding \| (\d+) \|", n2) / ex["N"])
    paper(G, "Welding same-department neighbours (%)", "75", 100 * num(r"^\| Welding \| \d+ \| [\d.]+ \| ([\d.]+) \|", n2))
    paper(G, "Mechanical share of corpus (%)", "29", 100 * num(r"^\| Mechanical \| (\d+) \|", n2) / ex["N"])
    paper(G, "Electronics share of corpus (%)", "29", 100 * num(r"^\| Electronics \| (\d+) \|", n2) / ex["N"])
    paper(G, "Mechanical same-department neighbours (%)", "75", 100 * num(r"^\| Mechanical \| \d+ \| [\d.]+ \| ([\d.]+) \|", n2))
    paper(G, "Electronics same-department neighbours (%)", "61", 100 * num(r"^\| Electronics \| \d+ \| [\d.]+ \| ([\d.]+) \|", n2))
    f3 = section(v2, "Fig. 3 (draft)")
    for y, k, n, p in (("2013", "1", "13", "8"), ("2014", "26", "85", "31"), ("2015", "19", "39", "49")):
        paper(G, f"Mechanical injection-mould theses {y} (k)", k, num(rf"Injection mould: .*?{y} (\d+)/(\d+)", f3))
        paper(G, f"Mechanical injection-mould theses {y} (n)", n, num(rf"Injection mould: .*?{y} (\d+)/(\d+)", f3, 2))
        paper(G, f"Mechanical injection-mould theses {y} (%)", p, num(rf"Injection mould: .*?{y} \d+/\d+ \((\d+)%\)", f3))

    G = "Label distribution"
    for y, v in (("2013", "16"), ("2014", "32"), ("2015", "32")):
        paper(G, f"Mechanical share of cohort {y} (%)", v,
              100 * num(rf"^- {y} \(n=\d+\): Mechanical (\d+)", f3) / num(rf"^- {y} \(n=(\d+)\)", f3))
    cs = section(v2, "Cohort tests")
    paper(G, "chi-square within departments, topics p", "0.32", num(r"^\| topics \| [\d.]+ \| \d+ \| [\d.]+ \| [\d.]+ \| \d+ \| ([\d.]+) \|", cs))
    paper(G, "chi-square within departments, TRIZ p", "0.23", num(r"^\| triz \| [\d.]+ \| \d+ \| [\d.]+ \| [\d.]+ \| \d+ \| ([\d.]+) \|", cs))
    paper(G, "chi-square within departments, methods p", "0.018", num(r"^\| methods \| [\d.]+ \| \d+ \| [\d.]+ \| [\d.]+ \| \d+ \| ([\d.]+) \|", cs))
    pm = num(r"^\| Mechanical \| methods \| [\d.]+ \| \d+ \| ([\d.]+) \|", cs)
    flag(G, "Mechanical methods p < 0.001", "< 0.001", pm < 0.001, f"{pm:.4f}")
    others = [num(rf"^\| {re.escape(d)} \| methods \| [\d.]+ \| \d+ \| ([\d.]+) \|", cs) for d in DEPTS if d != "Mechanical"]
    flag(G, "no other department's methods p below Bonferroni 0.0024", "none", min(others) >= 0.05 / 21, f"min {min(others):.4f}")
    paper(G, "education theses with power-electronics method (k)", "22", num(r"engineering-technical-education \| \d+ \| \d+ \| [\d.]+ \| \d+ \| power-electronic-conversion (\d+)", text(OUT / "paper_extras.md")))
    paper(G, "education theses (n)", "70", ex["n5_engineering-technical-education"]["theses"])
    paper(G, "administration theses with a TRIZ principle", "19", ex["n5_academic-learning-administration"]["with_triz"])
    paper(G, "administration theses (n)", "20", ex["n5_academic-learning-administration"]["theses"])
    paper(G, "education + administration theses", "90", ex["edu_adm"])
    paper(G, "of TRIZ #1 theses, education/administration", "45", ex["triz1_edu_adm"])
    paper(G, "theses labelled TRIZ #1", "140", ex["triz1"])

    G = "Innovation archetypes (Fig. 2)"
    n1 = section(nr, "N1")
    paper(G, "pairs with n >= 10", "137", num(r"^\| all \| (\d+) \|", n1))
    paper(G, "archetypes (lift > 1, q < 0.05)", "113", num(r"^\| all \| \d+ \| \d+ \| (\d+) \|", n1))
    fp, fs = num(r"Fig. 3 pairs: (\d+) plotted, (\d+) with", n1), num(r"Fig. 3 pairs: (\d+) plotted, (\d+) with", n1, 2)
    flag(G, "all plotted pairs are archetypes", "all", fp == fs, f"{fs:g}/{fp:g}")
    at = section(t2, "Fig. archetype trends")
    for pair, vals in (("industrial-equipment-production + MOULD", "1 8 13"), ("MOULD + 26", "1 8 15"),
                       ("engineering-technical-education + 1", "11 6 6"), ("feedback-and-process-control + 23", "10 13 8")):
        for y, p in zip(("2013", "2014", "2015"), vals.split()):
            paper(G, f"{pair} {y} (% of cohort)", p, num(rf": {re.escape(pair)}: .*?{y} ([\d.]+)%", at))

    G = "Connectedness and relatedness (Fig. 3)"
    fc = section(t2, "Fig. connectedness")
    mat = {d: [float(x) for x in re.search(rf"^- {re.escape(d)}: ([\d., ]+)$", fc.split("mean Jaccard between")[1], re.M)
                .group(1).split(", ")] for d in DEPTS}
    diag = {d: mat[d][i] for i, d in enumerate(DEPTS)}
    paper(G, "Electrical theses", "30", num(r"^- Electrical: n=(\d+)", fc))
    paper(G, "Welding mean overlap within", "0.23", diag["Welding"])
    paper(G, "Electrical mean overlap within", "0.19", diag["Electrical"])
    paper(G, "IPTM mean overlap within", "0.10", diag["IPTM"])
    paper(G, "Industrial mean overlap within", "0.10", diag["Industrial"])
    paper(G, "Civil & Env. mean overlap within", "0.14", diag["Civil & Env."])
    civ = [v for j, v in enumerate(mat["Civil & Env."]) if DEPTS[j] != "Civil & Env."]
    paper(G, "Civil & Env. overlap with other departments, lowest", "0.02", min(civ))
    paper(G, "Civil & Env. overlap with other departments, highest", "0.06", max(civ))
    per = {d: num(rf"^- {re.escape(d)}: n=\d+, median S=[\d.]+, periphery (\d+)", fc) for d in DEPTS}
    flag(G, "Civil & Env. has the most peripheral theses", "Civil & Env.", max(per, key=per.get) == "Civil & Env.",
         f"{max(per, key=per.get)} {max(per.values()):g}")
    top = sorted(((mat[a][j], a, DEPTS[j]) for i, a in enumerate(DEPTS) for j in range(i + 1, len(DEPTS))), reverse=True)[:2]
    flag(G, "top cross-department overlaps: Electronics-Electrical, Electronics-IPTM", "these two",
         {frozenset(x[1:]) for x in top} == {frozenset(("Electronics", "Electrical")), frozenset(("Electronics", "IPTM"))},
         "; ".join(f"{a}-{b} {v:.3f}" for v, a, b in top))
    mech = re.search(r"^- Mechanical: 2013 ([\d.]+), 2014 ([\d.]+), 2015 ([\d.]+)", section(t2, "Table IV v2"), re.M)
    paper(G, "Mechanical within-cohort overlap 2015", "0.22", float(mech.group(3)))
    paper(G, "Mechanical within-cohort overlap 2013", "0.13", float(mech.group(1)))
    paper(G, "Mechanical within-cohort overlap 2014", "0.12", float(mech.group(2)))
    b = ex["bridge_Electrical_Electronics"]
    paper(G, "Electrical-Electronics shared labels that are TRIZ #1 (%)", "15", 100 * b["triz1"])
    paper(G, "Electrical-Electronics shared labels that are sensing (%)", "11", 100 * b["sensing"])
    paper(G, "periphery: theses with the lowest 10% strength", "46",
          num(r"periphery threshold \(bottom decile of strength, (\d+) theses\)", fc))

    G = "Methods and limitations"
    paper(G, "theses without a TRIZ principle", "14", ex["no_triz"])
    yes = re.search(r"'yes' rate second model ([\d.]+)%, p3 ([\d.]+)%", co)
    paper(G, "second model: no TRIZ (% of sample)", "18", 100 - float(yes.group(1)))
    paper(G, "original model: no TRIZ (% of sample)", "2", 100 - float(yes.group(2)))
    c = ex["cost_per_thesis_p1_plus_p3"]
    paper(G, "seconds per thesis (about)", "30", c["seconds"], about=True)
    paper(G, "input tokens per thesis (about)", "46000", c["input_tokens"], about=True)
    paper(G, "output tokens per thesis (about)", "2000", c["output_tokens"], about=True)


def main() -> int:
    run_all()
    checks()
    lines = ["# Reproduction check", "", "| group | check | paper / committed | reproduced | result |", "|---|---|---|---|---|"]
    for g, n, a, b, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  [{g}] {n}: paper/committed {a} | reproduced {b}")
        lines.append(f"| {g} | {n} | {a} | {b} | {'PASS' if ok else 'FAIL'} |")
    nf = sum(not r[4] for r in results)
    print(f"\n{len(results)} checks, {len(results) - nf} PASS, {nf} FAIL")
    lines += ["", f"{len(results)} checks, {len(results) - nf} PASS, {nf} FAIL", ""]
    (OUT / "check_report.md").write_text("\n".join(lines), encoding="utf-8")
    return 1 if nf else 0


if __name__ == "__main__":
    raise SystemExit(main())

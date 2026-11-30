"""paper_extras.py - counts quoted in the paper that no single vault script printed (written for this release).

  - quote verification: evidence quotes per thesis (core improvement + every topic, method and TRIZ label), and the
    near-verbatim matches flagged by the validator (status_p3.csv n_warn), as in paper_assets.py
  - graph size: distinct labels per dimension, labels per thesis, label hubs, thesis-label edges
  - N5: TRIZ on education / administration theses; TRIZ #1 counts
  - cross-department bridges: share of the labels shared between theses of two departments
  - cost: tokens and seconds per call from data/run_logs/codex_log.csv

Writes results/reproduced/paper_extras.md and paper_extras.json. ASCII-only stdout.
"""
from __future__ import annotations

import json
import statistics as st
from collections import Counter

from data_io import DATA, OUT, OUTPUTS, iter_theses, load_graph, load_outputs, read_rows

EDU, ADM = "engineering-technical-education", "academic-learning-administration"
DIMS = ("topics", "methods", "triz")


def main() -> int:
    g = load_graph()
    th = g["theses"]
    N = len(th)
    dept = {fm["id"]: fm["department"] for _p, fm, _l, _b in iter_theses()}
    res: dict = {"N": N}
    md = ["# Extra counts quoted in the paper", "", f"corpus_version {g.get('corpus_version')}; N = {N}.", ""]

    # quote verification (paper_assets.py: 1 core-improvement quote + one per label)
    stp = read_rows(OUTPUTS / "status_p3.csv")
    p3 = load_outputs("p3")
    n_ev = 0
    for r in stp:
        d = p3[r["id"]]
        n_ev += 1 + len(d.get("topics", [])) + len(d.get("methods", [])) + (len(d["triz"]) if d["triz"] != "none" else 0)
    n_fz = sum(int(r["n_warn"] or 0) for r in stp)
    cfg_fz = [ln for ln in (DATA / "config.yaml").read_text(encoding="utf-8").splitlines() if "evidence_fuzzy_min" in ln]
    res.update(quotes=n_ev, quotes_near_verbatim=n_fz, quotes_verbatim=n_ev - n_fz)
    md += ["## Quote verification", "",
           f"- evidence quotes: {n_ev} ({len(stp)} theses); verbatim {n_ev - n_fz}; near-verbatim {n_fz}",
           f"- near-verbatim threshold (config): `{cfg_fz[0].strip() if cfg_fz else 'n/a'}`", ""]

    # extraction: excerpt repair log (ops/relabel/repair_2026-10-30.csv, released as data/run_logs/excerpt_repair.csv)
    rep = [r for r in read_rows(DATA / "run_logs" / "excerpt_repair.csv") if r["changed"] == "True"]
    legacy = {"pua", "latin", "control"}

    def toks(r, inner):
        out = set()
        for t in r["reasons"].split(";"):
            if t.startswith("in_excerpt:"):
                out |= set(t.split(":", 1)[1].split("+")) if inner else set()
            else:
                out.add(t)
        return out
    n_leg = sum(bool(toks(r, True) & legacy) for r in rep)
    n_leg_file = sum(bool(toks(r, False) & legacy) for r in rep)
    by = {k: sum(k in toks(r, False) for r in rep) for k in ("pua", "latin", "control", "collision")}
    fb_old = sum(r["old_fallback"] == "True" for r in rep)
    fb_new = sum(r["new_fallback"] == "True" for r in rep)
    status = Counter(fm.get("extraction_status") for _p, fm, _l, _b in iter_theses())
    res.update(repaired=len(rep), legacy=n_leg, legacy_file_level=n_leg_file, legacy_by_type=by,
               fallback_before=fb_old, fallback_after=fb_new, extraction_status=dict(status))
    md += ["## Extraction", "",
           f"- triage status of the {N} theses: " + ", ".join(f"{k} {v}" for k, v in sorted(status.items())),
           f"- excerpts changed by the deterministic repair: {len(rep)} ({100 * len(rep) / N:.1f}%)",
           f"- of these with a legacy Thai font encoding: {n_leg} ({100 * n_leg / N:.0f}% of {N}); {n_leg_file} detected in "
           f"the source text, {n_leg - n_leg_file} only inside the excerpt",
           f"- by encoding (source-text detection, overlapping): private-use tone marks {by['pua']}, Latin-1 stand-ins "
           f"{by['latin']}, control-byte stand-ins {by['control']}; id collisions fixed {by['collision']}",
           f"- chapter detection fell back to a blind cut: {fb_old} before repair, {fb_new} after", ""]

    # graph size
    distinct = {d: len({x for r in th.values() for x in r[d] if x and x != "none"}) for d in DIMS}
    per = {d: sum(len([x for x in r[d] if x and x != "none"]) for r in th.values()) / N for d in DIMS}
    edges = sum(len([x for x in r[d] if x and x != "none"]) for r in th.values() for d in DIMS)
    no_triz = sum(1 for r in th.values() if not [x for x in r["triz"] if x and x != "none"])
    res.update(distinct=distinct, per_thesis={d: round(v, 2) for d, v in per.items()}, hubs=sum(distinct.values()),
               edges=edges, no_triz=no_triz)
    md += ["## Thesis-label graph", "",
           f"- distinct labels: topics {distinct['topics']}, methods {distinct['methods']}, TRIZ principles {distinct['triz']}"
           f" ({sum(distinct.values())} label hubs)",
           f"- labels per thesis: topics {per['topics']:.2f}, methods {per['methods']:.2f}, TRIZ {per['triz']:.2f}",
           f"- thesis-label edges: {edges}", f"- theses without a TRIZ principle: {no_triz}", ""]

    # N5
    md += ["## N5 - TRIZ on education and administration theses", "",
           "| topic | theses | with >=1 TRIZ | mean principles | TRIZ #1 | top methods |", "|---|---:|---:|---:|---:|---|"]
    ea = set()
    for tp in (EDU, ADM):
        ids = [t for t, r in th.items() if tp in r["topics"]]
        ea |= set(ids)
        k = [len([x for x in th[t]["triz"] if x and x != "none"]) for t in ids]
        n1 = sum("1" in th[t]["triz"] for t in ids)
        mc = Counter(m for t in ids for m in th[t]["methods"]).most_common(5)
        res[f"n5_{tp}"] = {"theses": len(ids), "with_triz": sum(x > 0 for x in k), "mean": round(sum(k) / len(k), 2),
                           "triz1": n1}
        md.append(f"| {tp} | {len(ids)} | {sum(x > 0 for x in k)} | {sum(k) / len(k):.2f} | {n1} | "
                  + ", ".join(f"{m} {c}" for m, c in mc) + " |")
    t1 = [t for t, r in th.items() if "1" in r["triz"]]
    res.update(triz1=len(t1), triz1_edu_adm=len(set(t1) & ea), edu_adm=len(ea))
    md += ["", f"- TRIZ #1 is on {len(t1)} theses; {len(set(t1) & ea)} of them are education/administration theses "
           f"({len(ea)} theses, {100 * len(ea) / N:.0f}% of the corpus).", ""]

    # bridges
    md += ["## Cross-department bridges", "",
           "Over all pairs of theses from two departments: share of the shared labels that are TRIZ #1 or "
           "sensing-and-data-acquisition (computed for this release; the paper rounds these).", ""]
    lab = {t: {f"{d}:{x}" for d in DIMS for x in r[d] if x and x != "none"} for t, r in th.items()}
    for a, b in (("Electrical", "Electronics"), ("Electronics", "Information")):
        A = [t for t in th if dept[t].startswith(a)]
        B = [t for t in th if dept[t].startswith(b)]
        sh = Counter()
        for x in A:
            for y in B:
                sh.update(lab[x] & lab[y])
        tot = sum(sh.values())
        s1, s2 = sh["triz:1"] / tot, sh["methods:sensing-and-data-acquisition"] / tot
        res[f"bridge_{a}_{b}"] = {"triz1": round(s1, 3), "sensing": round(s2, 3)}
        md.append(f"- {a} x {b}: TRIZ #1 {100 * s1:.1f}%, sensing & data acquisition {100 * s2:.1f}% of shared labels")
    md.append("")

    # cost
    log = read_rows(DATA / "run_logs" / "codex_log.csv")
    md += ["## Cost (Codex CLI, gpt-5.6-sol, reasoning effort medium)", "",
           "Successful calls only (`result = ok`); 'limited' calls were rate-limited and retried.", "",
           "| phase | calls ok | theses | mean s | mean input tokens | mean cached input | mean output tokens |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    cost = {}
    for ph in ("p1", "p3", "p4"):
        rr = [r for r in log if r["phase"] == ph and r["result"] == "ok"]
        f = lambda k: st.mean(float(r[k] or 0) for r in rr)  # noqa: E731
        cost[ph] = {k: f(k) for k in ("seconds", "input_tokens", "cached_input_tokens", "output_tokens")}
        md.append(f"| {ph} | {len(rr)} | {len({r['id'] for r in rr})} | {f('seconds'):.1f} | {f('input_tokens'):,.0f} | "
                  f"{f('cached_input_tokens'):,.0f} | {f('output_tokens'):,.0f} |")
    coding = {k: cost["p1"][k] + cost["p3"][k] for k in cost["p1"]}
    tot_in = sum(float(r["input_tokens"] or 0) for r in log)
    tot_cached = sum(float(r["cached_input_tokens"] or 0) for r in log)
    tot_out = sum(float(r["output_tokens"] or 0) for r in log)
    res["cost_per_thesis_p1_plus_p3"] = {k: round(v, 1) for k, v in coding.items()}
    md += ["", f"Per thesis, open coding (p1) + label assignment (p3): about {coding['seconds']:.0f} s, "
           f"{coding['input_tokens']:,.0f} input tokens ({coding['cached_input_tokens']:,.0f} cached) and "
           f"{coding['output_tokens']:,.0f} output tokens (paper: about 30 s, 46,000 and 2,000).",
           f"All logged calls (p1, p3, p4, incl. retries): {len(log)} calls, {tot_in / 1e6:.1f}M input tokens "
           f"({tot_cached / 1e6:.1f}M cached), {tot_out / 1e6:.2f}M output tokens.",
           "Codebook induction (p2) calls are not in this log.",
           "After labelling, every measure is computed by the scripts with no model calls.", ""]
    (OUT / "paper_extras.md").write_text("\n".join(md), encoding="utf-8")
    (OUT / "paper_extras.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"quotes {n_ev} near {n_fz}; distinct {distinct}; edges {edges}; triz1 {len(t1)} edu/adm {len(set(t1) & ea)}"
          f"/{len(ea)}; per-thesis cost s {coding['seconds']:.1f} in {coding['input_tokens']:.0f} out "
          f"{coding['output_tokens']:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

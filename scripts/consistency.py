"""consistency.py - labelling consistency on the 50-thesis sample (paper, Framework Validation).

Same statistics as the vault's relabel_checks.py section (b) and cross_model_check.report():
pooled Cohen's kappa over (thesis x label) presence per dimension (TRIZ "none" counts as its own label),
exact-set agreement and mean Jaccard; TRIZ applicability (any principle vs none) for the second model vs p3,
and the list of theses where the two disagree. The comparison code (compare, kappa, jaccard) is copied verbatim
in stats_core.py; label sets are read from data/model_outputs/ by data_io.load_sets.

Writes results/reproduced/consistency.md. ASCII-only stdout.  Usage: python scripts/consistency.py
"""
from __future__ import annotations

import json

from data_io import OUT, OUTPUTS, load_sets, now
from stats_core import DIMS, compare, kappa


def main() -> int:
    p3, p4, cl = load_sets("p3"), load_sets("p4"), load_sets("sonnet")
    info = json.loads((OUTPUTS / "sonnet_run_info.json").read_text(encoding="utf-8"))
    rows = [("Codex p3 vs Codex p4 (same model, independent re-run)", *compare(p3, p4)),
            (f"{info['model']} vs Codex p3 (second model)", *compare(cl, p3)),
            (f"{info['model']} vs Codex p4", *compare(cl, p4))]
    md = ["# Labelling consistency (50-thesis sample)", "",
          f"Generated {now()} by scripts/consistency.py. p3 = the released labels (gpt-5.6-sol), p4 = an independent "
          f"re-run of the same model and prompt on the 50-thesis sample, second model = `{info['model']}` with the same "
          "prompt, excerpts and locked codebook.", "",
          "Pooled Cohen's kappa over (thesis x label) presence; TRIZ \"none\" counts as its own label. "
          "These are consistency measures, not correctness.", "",
          "| comparison | n | dimension | pooled kappa | exact-set agreement | mean Jaccard |",
          "|---|---:|---|---:|---:|---:|"]
    for name, n, res in rows:
        for dim in DIMS:
            k, ex, mj = res[dim]
            md.append(f"| {name} | {n} | {dim} | {k:.3f} | {ex:.1%} | {mj:.3f} |")
            print(f"{name[:40]:40s} n={n:2d} {dim:7s}: kappa={k:.3f} exact={ex:.1%} jaccard={mj:.3f}")
    both = sorted(set(cl) & set(p3))
    applic = [(int("none" not in cl[t]["triz"]), int("none" not in p3[t]["triz"])) for t in both]
    ag = sum(a == b for a, b in applic) / len(applic)
    dis = [t for t, (a, b) in zip(both, applic) if a != b]
    only_p3 = [t for t, (a, b) in zip(both, applic) if b and not a]
    md += ["", f"TRIZ applicability (yes/no), second model vs p3: agreement {ag:.1%}, kappa {kappa(applic):.3f}; "
           f"'yes' rate second model {sum(a for a, _ in applic) / len(applic):.1%}, p3 "
           f"{sum(b for _, b in applic) / len(applic):.1%}.", "",
           f"Disagreements: {len(dis)} theses, of which {len(only_p3)} are 'p3 applies a principle, second model none': "
           + ", ".join(only_p3) + "."]
    print(f"TRIZ applicability: agreement {ag:.1%} yes-rate second {sum(a for a, _ in applic) / len(applic):.1%} "
          f"p3 {sum(b for _, b in applic) / len(applic):.1%}; disagreements {len(dis)} (p3-only {len(only_p3)})")
    (OUT / "consistency.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("wrote results/reproduced/consistency.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

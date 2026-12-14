"""Exploratory (added 2026-12-12, after the RQ1 results were seen): PRMSE for each AI judge.

PRMSE = proportional reduction in mean squared error in predicting the human true score (Haberman & Qian,
2007; Loukina et al., 2020; Casabianca et al., 2023). It is the ETS-style true-score accuracy measure:
    T = the human true score (expected rating over raters), H = one human rating, M = the AI's score
    var(T)     = cov(H1, H2)                      (the two raters share only the true score)
    sigma2_e   = E[(H1 - H2)^2] / 2               (error variance of one human rating)
    MSE(M : T) = E[(M - mean(H1, H2))^2] - sigma2_e / 2
    PRMSE(M)   = 1 - MSE(M : T) / var(T)
Unlike a correlation, PRMSE counts the AI's severity and scale use as error (Casabianca et al., 2023, eq. 1).
Benchmark: a single human rater, PRMSE(H) = 1 - sigma2_e / var(T). Also shown: the squared true-score
correlation (the PRMSE the AI would reach after the best possible linear rescaling).

Scores: raw AI scores; the registered calibration (least-squares line on 100 training essays); the
exploratory equated calibration (mean and SD matched). Calibrated scores are kept unrounded, as in
Casabianca et al. 95% bootstrap interval (2,000 draws, by essay) for AI minus single human.

Writes results/prmse-report.md and results/prmse-results.csv.
Run (from the study folder):  python scripts/analysis_prmse.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import load_ai, calibrate, SEED, DRAWS  # noqa: E402

RESULTS = ROOT / "results"
JUDGES = ["haiku", "sonnet", "opus", "fable", "qwen"]


def prmse_parts(m, h1, h2):
    """Rows = bootstrap draws (or one row). Returns PRMSE(AI), PRMSE(single human), squared true-score r."""
    m, h1, h2 = (np.atleast_2d(x).astype(float) for x in (m, h1, h2))
    c1, c2 = h1 - h1.mean(1, keepdims=True), h2 - h2.mean(1, keepdims=True)
    var_t = (c1 * c2).mean(1)
    s2e = ((h1 - h2) ** 2).mean(1) / 2
    hbar = (h1 + h2) / 2
    mse = ((m - hbar) ** 2).mean(1) - s2e / 2
    p_ai = 1 - mse / var_t
    p_h = 1 - s2e / var_t
    cm = m - m.mean(1, keepdims=True)
    cov_mt = (cm * (c1 + c2) / 2).mean(1)            # cov(M, T) = cov(M, H)
    rho2 = cov_mt ** 2 / (var_t * cm.var(1))
    r_hh = var_t / np.sqrt(c1.var(1) * c2.var(1))   # a single rater's squared true-score r = r(H1, H2)
    return p_ai, p_h, rho2, r_hh


def main():
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    test = humans[humans.split == "test"]
    ai, _ = load_ai()
    ai = {j: ai[j] for j in JUDGES}
    versions = {"raw": ai, "calibrated (registered)": calibrate(humans, ai, "fit")[0],
                "calibrated (equated)": calibrate(humans, ai, "matched")[0]}
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(test), size=(DRAWS, len(test)))

    rows = []
    for version, scores in versions.items():
        for j in JUDGES:
            for t in TRAITS:
                d = pd.concat([scores[j][t].rename("m"), test[f"{t}_1"].rename("h1"), test[f"{t}_2"].rename("h2")],
                              axis=1, join="inner").dropna()
                m, h1, h2 = d.m.to_numpy(), d.h1.to_numpy(), d.h2.to_numpy()
                p_ai, p_h, rho2, r_hh = (x[0] for x in prmse_parts(m, h1, h2))
                row = {"version": version, "judge": j, "trait": t, "essays": len(d), "prmse_ai": p_ai,
                       "prmse_human": p_h, "diff": p_ai - p_h, "rho2_true": rho2, "rho2_human": r_hh,
                       "rho2_diff": rho2 - r_hh}
                if t == "Overall" or version == "raw":
                    b_ai, b_h, b_r2, b_rhh = prmse_parts(m[idx], h1[idx], h2[idx]) if len(d) == len(test) else \
                        prmse_parts(*(x[rng.integers(0, len(d), size=(DRAWS, len(d)))] for x in (m, h1, h2)))
                    lo, hi = np.percentile(b_ai - b_h, [2.5, 97.5])
                    lo2, hi2 = np.percentile(b_r2 - b_rhh, [2.5, 97.5])
                    row.update(diff_lo=lo, diff_hi=hi, rho2_lo=lo2, rho2_hi=hi2)
                rows.append(row)
    res = pd.DataFrame(rows)
    res.to_csv(RESULTS / "prmse-results.csv", index=False)

    def verdict(r):
        if pd.isna(r.get("diff_lo")):
            return ""
        return "higher" if r.diff_lo > 0 else "lower" if r.diff_hi < 0 else "no clear difference"

    L = ["# PRMSE: accuracy in predicting the human true score (exploratory)", "",
         "Built by scripts/analysis_prmse.py. Added 2026-12-12, after the RQ1 results were seen, so exploratory. "
         "PRMSE = 1 - MSE(score : true score) / var(true score), estimated from the two human ratings per essay "
         "(Haberman & Qian, 2007; Casabianca et al., 2023). It counts severity and scale use as error. "
         "Benchmark: a single human rater. Squared true-score r = the PRMSE after the best possible linear "
         "rescaling. 2,518 ELLIPSE test essays; 95% bootstrap interval of AI minus single human (2,000 draws).", ""]
    ov = res[res.trait == "Overall"]
    L += ["## Overall score", "",
          "| Judge | Single human | Raw AI | AI minus human (95% CI) | Registered calibration | AI minus human (95% CI) | Equated calibration | AI minus human (95% CI) | Squared true-score r (single human) | AI minus human (95% CI) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for j in JUDGES:
        r = {v: ov[(ov.version == v) & (ov.judge == j)].iloc[0] for v in versions}
        cells = []
        for v in versions:
            x = r[v]
            cells += [f"{x.prmse_ai:.3f}", f"{x['diff']:+.3f} ({x.diff_lo:+.3f} to {x.diff_hi:+.3f}) {verdict(x)}"]
        x = r["raw"]
        v2 = "higher" if x.rho2_lo > 0 else "lower" if x.rho2_hi < 0 else "no clear difference"
        L.append(f"| {j} | {x.prmse_human:.3f} | " + " | ".join(cells) +
                 f" | {x.rho2_true:.3f} ({x.rho2_human:.3f}) | {x.rho2_diff:+.3f} ({x.rho2_lo:+.3f} to {x.rho2_hi:+.3f}) {v2} |")
    L += ["", "## All seven scores, raw AI scores: PRMSE (single human in brackets)", "",
          "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    raw = res[res.version == "raw"]
    for j in JUDGES:
        cells = []
        for t in TRAITS:
            x = raw[(raw.judge == j) & (raw.trait == t)].iloc[0]
            cells.append(f"{x.prmse_ai:.2f} ({x.prmse_human:.2f}) {verdict(x)}")
        L.append(f"| {j} | " + " | ".join(cells) + " |")
    L += ["", "## All seven scores, equated calibration: AI minus single human", "",
          "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    eq = res[res.version == "calibrated (equated)"]
    for j in JUDGES:
        L.append(f"| {j} | " + " | ".join(f"{eq[(eq.judge == j) & (eq.trait == t)].iloc[0]['diff']:+.3f}"
                                         for t in TRAITS) + " |")
    L += ["", "Reading: a single human rater's PRMSE is low because one rating carries a lot of error relative to "
          "the true-score variance. An AI above it predicts the true score better than one trained rater does, "
          "including its severity; below it, worse."]
    (RESULTS / "prmse-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

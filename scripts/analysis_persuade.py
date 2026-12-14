"""Step 8, RQ1 check on PERSUADE 2.0 (analysis-plan.md, PERSUADE decisions under the samples table).

PERSUADE gives only the final (adjudicated) holistic score, 1-6, not each grader's. So each AI's agreement
with that final score is compared with the published agreement between the two human graders before
adjudication: weighted kappa .745 and r .750 (Crossley et al., 2024 preprint, whole corpus). The industry
check uses the same benchmark (AI no more than 0.10 below). Caveat: an adjudicated score is more reliable
than one grader's, so this comparison slightly favours the AI; and the preprint doesn't say whether its
kappa is linear or quadratic, so both are shown.

The 500 essays were drawn by group (all English learners, 150 students with a disability, 247 others), so
every number is weighted back to the full test half with the sample's weights. 95% bootstrap intervals
(2,000 draws, by essay, within each group so the group sizes stay fixed). Also: scale use, and the
unweighted numbers for reference.

Writes results/persuade-rq1-report.md and results/persuade-rq1.csv. Judges with no score file yet are skipped.
Run (from the study folder):  python scripts/analysis_persuade.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]
BENCH_KAPPA, BENCH_R, ETS = 0.745, 0.750, 0.10
DRAWS, SEED = 2000, 20261210
CATS = 6


def weighted_kappa(a, b, w, power):
    """Cohen's kappa with quadratic (power 2) or linear (power 1) disagreement weights; w = essay weights."""
    obs = np.zeros((CATS, CATS))
    np.add.at(obs, (a - 1, b - 1), w)
    obs /= obs.sum()
    exp = np.outer(obs.sum(1), obs.sum(0))
    dis = np.abs(np.subtract.outer(np.arange(CATS), np.arange(CATS))) ** power
    return 1 - (dis * obs).sum() / (dis * exp).sum()


def weighted_r(a, b, w):
    w = w / w.sum()
    ma, mb = (w * a).sum(), (w * b).sum()
    cov = (w * (a - ma) * (b - mb)).sum()
    return cov / np.sqrt((w * (a - ma) ** 2).sum() * (w * (b - mb) ** 2).sum())


def measures(a, b, w):
    return {"qwk": weighted_kappa(a, b, w, 2), "lwk": weighted_kappa(a, b, w, 1), "r": weighted_r(a, b, w),
            "exact": np.average(a == b, weights=w), "adjacent": np.average(np.abs(a - b) <= 1, weights=w),
            "ai_mean": np.average(a, weights=w), "human_mean": np.average(b, weights=w)}


def main():
    sample = pd.read_csv(ROOT / "data" / "samples" / "persuade.csv").set_index("text_id_kaggle")
    rng = np.random.default_rng(SEED)
    strata = {k: np.flatnonzero(sample.stratum.to_numpy() == k) for k in sample.stratum.unique()}
    rows, shares = [], {}
    for judge in JUDGES:
        f = RESULTS / "scores" / f"persuade-{judge}.csv"
        if not f.exists():
            print(f"skip {judge}: no scores yet")
            continue
        sc = pd.read_csv(f, dtype={"item_id": str})
        sc = sc[sc.repeat == 1].drop_duplicates("item_id").set_index("item_id").Holistic
        usable = sc.reindex(sample.index).notna()
        d = sample[usable]
        a = sc.reindex(d.index).to_numpy(int)
        b = d.human_score.to_numpy(int)
        w = d.weight.to_numpy(float)
        point = measures(a, b, w)
        pos = {k: np.flatnonzero(d.stratum.to_numpy() == k) for k in strata}
        boot = []
        for _ in range(DRAWS):
            ix = np.concatenate([rng.choice(v, len(v)) for v in pos.values()])
            boot.append(measures(a[ix], b[ix], w[ix]))
        boot = pd.DataFrame(boot)
        row = {"judge": judge, "scored": len(sc), "usable": int(usable.sum())}
        for k, v in point.items():
            row[k] = v
            lo, hi = np.percentile(boot[k], [2.5, 97.5])
            row[f"{k}_lo"], row[f"{k}_hi"] = lo, hi
        row["qwk_vs_bench"] = point["qwk"] - BENCH_KAPPA
        row["r_vs_bench"] = point["r"] - BENCH_R
        row["ets_pass_qwk"] = point["qwk"] >= BENCH_KAPPA - ETS
        row["unweighted_qwk"] = weighted_kappa(a, b, np.ones_like(w), 2)
        rows.append(row)
        shares[judge] = [np.average(a == k, weights=w) for k in range(1, CATS + 1)]
        shares["human (final score)"] = [np.average(b == k, weights=w) for k in range(1, CATS + 1)]
    res = pd.DataFrame(rows)
    res.to_csv(RESULTS / "persuade-rq1.csv", index=False)

    L = ["# RQ1 check on PERSUADE 2.0 (holistic score, 1-6)", "",
         "Built by scripts/analysis_persuade.py. 500 independent essays from the test half, weighted back to the "
         "full set. The AI is compared with the final (adjudicated) score; the benchmark is the published "
         f"agreement between two human graders before adjudication: weighted kappa {BENCH_KAPPA}, r {BENCH_R} "
         "(Crossley et al., 2024 preprint). This slightly favours the AI (the final score is more reliable than "
         "one grader's). 95% bootstrap intervals, 2,000 draws.", "",
         "| Judge | Usable | QWK (interval) | Linear kappa | r (interval) | QWK minus benchmark | r minus benchmark | Industry check (QWK) | Exact | Within 1 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.judge} | {r.usable}/{r.scored} | {r.qwk:.3f} ({r.qwk_lo:.3f} to {r.qwk_hi:.3f}) | {r.lwk:.3f} | "
                 f"{r.r:.3f} ({r.r_lo:.3f} to {r.r_hi:.3f}) | {r.qwk_vs_bench:+.3f} | {r.r_vs_bench:+.3f} | "
                 f"{'pass' if r.ets_pass_qwk else 'fail'} | {r.exact:.0%} | {r.adjacent:.0%} |")
    L += ["", "Reading the intervals: when the whole QWK or r interval sits below the benchmark, the AI agrees with "
          "the final score less well than two human graders agree with each other, even with the comparison "
          "tilted in its favour.", "",
          "## Scale use (weighted)", "",
          "| Judge | Mean (human mean) | Share 1 / 2 / 3 / 4 / 5 / 6 |", "|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.judge} | {r.ai_mean:.2f} ({r.human_mean:.2f}) | "
                 + " / ".join(f"{v:.0%}" for v in shares[r.judge]) + " |")
    if shares:
        L.append("| human (final score) | | " + " / ".join(f"{v:.0%}" for v in shares["human (final score)"]) + " |")
    L += ["", "Unweighted QWK (the 500 essays as drawn, for reference): "
          + ", ".join(f"{r.judge} {r.unweighted_qwk:.3f}" for r in res.itertuples()) + "."]
    (RESULTS / "persuade-rq1-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

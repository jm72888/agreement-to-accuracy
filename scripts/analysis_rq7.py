"""Step 8, RQ7: model size, cost, and what helps.

1. Across models: the headline accuracy numbers side by side with cost per 1,000 essays (Batch API prices as
   billed, including prompt caching; from the cost column of each main run) and, for Qwen, seconds per essay
   on the host's Mac. The plan said "core set" because Opus and Fable were first planned for 500 essays; all five
   judges ended up scoring all 2,518 test essays, so the full test set is used (more precise; logged).
   Step-ups compared with a paired bootstrap on the same essays: correlation with the graders' average,
   Haiku -> Sonnet -> Opus -> Fable (2,000 draws).
2. Sonnet, what helps (each against Sonnet's plain rubric-only run on the same essays, using the RQ1 gap test):
   - with examples (500 essays)
   - averaged over 3 runs (300 essays)
   - calibrated (from rq1-results.csv: registered fit and the exploratory matched version)
Prediction H7: accuracy rises from Haiku to Sonnet to Opus to Fable, with smaller gains at each step up;
calibration helps accuracy most; averaging helps consistency more than accuracy.

Writes results/rq7-report.md and results/rq7-results.csv.
Run (from the study folder):  python scripts/analysis_rq7.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import RUNS, DRAWS, SEED, gap_stats, verdict, load_ai, corr_rows  # noqa: E402

RESULTS = ROOT / "results"
ORDER = ["haiku", "sonnet", "opus", "fable", "qwen"]


def cost_per_1000(judge):
    d = pd.concat([pd.read_csv(RESULTS / "scores" / f"{r}.csv") for r in RUNS[judge]])
    d = d[d.repeat == 1]
    if "cost" in d:
        return d.cost.sum() / len(d) * 1000, np.nan
    return 0.0, d.seconds.mean()


def gap_test(ai, g1, g2, rng):
    idx = rng.integers(0, len(ai), size=(DRAWS, len(ai)))
    point, boot = gap_stats(ai, g1, g2), gap_stats(ai, g1, g2, idx)
    out = {}
    for m in ("r", "qwk"):
        lo, hi = np.percentile(boot[m]["gap"], [2.5, 97.5])
        out.update({f"{m}_gap": point[m]["gap"][0], f"{m}_lo": lo, f"{m}_hi": hi, f"{m}_verdict": verdict(lo, hi)})
    return out


def main():
    humans, _ = load()
    test = humans[humans.split == "test"].set_index("text_id_kaggle")
    rq1 = pd.read_csv(RESULTS / "rq1-results.csv")
    ai, _ = load_ai()
    rng = np.random.default_rng(SEED)

    # 1. models side by side
    ov = rq1[(rq1.trait == "Overall")]
    rows = []
    for j in ORDER:
        a = ov[(ov["sample"] == "all") & (ov.judge == j)].iloc[0]
        c = ov[(ov["sample"] == "calibrated") & (ov.judge == j)].iloc[0]
        mt = ov[(ov["sample"] == "matched") & (ov.judge == j)].iloc[0]
        cost, secs = cost_per_1000(j)
        rows.append({"judge": j, "r_gap": a.r_gap, "r_verdict": a.r_verdict, "qwk_gap": a.qwk_gap,
                     "qwk_gap_calibrated": c.qwk_gap, "qwk_gap_matched": mt.qwk_gap, "true_r": a.true_r_ai,
                     "cost_per_1000": cost, "seconds_per_essay": secs})
    models = pd.DataFrame(rows)

    avg = ((test.Overall_1 + test.Overall_2) / 2).to_numpy()
    ids = test.index
    idx = rng.integers(0, len(ids), size=(DRAWS, len(ids)))
    steps = []
    for lo_m, hi_m in (("haiku", "sonnet"), ("sonnet", "opus"), ("opus", "fable")):
        a, b = ai[lo_m].loc[ids, "Overall"].to_numpy(float), ai[hi_m].loc[ids, "Overall"].to_numpy(float)
        d_point = corr_rows(b, avg)[0] - corr_rows(a, avg)[0]
        d_boot = corr_rows(b[idx], avg[idx]) - corr_rows(a[idx], avg[idx])
        lo, hi = np.percentile(d_boot, [2.5, 97.5])
        steps.append({"step": f"{lo_m} -> {hi_m}", "r_gain": d_point, "lo": lo, "hi": hi})
    steps = pd.DataFrame(steps)

    # 2. Sonnet conditions
    cond = []
    base = ai["sonnet"]
    ex = pd.read_csv(RESULTS / "scores" / "examples-sonnet.csv", dtype={"item_id": str})
    ex = ex[ex.repeat == 1].drop_duplicates("item_id").set_index("item_id")
    reps = pd.concat([pd.read_csv(RESULTS / "scores" / f"{f}.csv", dtype={"item_id": str})
                      for f in ("main-sonnet", "repeat-sonnet")]).drop_duplicates(["item_id", "repeat"])
    n = reps.groupby("item_id").repeat.nunique()
    reps = reps[reps.item_id.isin(n[n == 3].index)]
    mean3 = reps.groupby("item_id")[TRAITS].mean()
    for name, scores in (("with examples", ex[TRAITS]), ("averaged over 3 runs", mean3)):
        for t in TRAITS:
            ok = test[f"{t}_1"].notna() & test[f"{t}_2"].notna()
            sub = test.index[ok].intersection(scores.index)
            g1, g2 = test.loc[sub, f"{t}_1"].to_numpy(int), test.loc[sub, f"{t}_2"].to_numpy(int)
            rb = np.random.default_rng(SEED)
            plain = gap_test(base.loc[sub, t].to_numpy(float), g1, g2, rb)
            rb = np.random.default_rng(SEED)
            new = gap_test(scores.loc[sub, t].to_numpy(float), g1, g2, rb)
            cond.append({"condition": name, "trait": t, "essays": len(sub),
                         **{f"plain_{k}": v for k, v in plain.items()}, **{f"new_{k}": v for k, v in new.items()}})
    cond = pd.DataFrame(cond)
    pd.concat([models.assign(table="models"), steps.assign(table="steps"), cond.assign(table="sonnet_conditions")]
              ).to_csv(RESULTS / "rq7-results.csv", index=False)

    L = ["# RQ7 results: model size, cost, and what helps", "",
         "Built by scripts/analysis_rq7.py. All 2,518 test essays (the plan's core set grew to the full test set "
         "once every judge scored it). Gaps are AI minus a second human grader (RQ1 test), Overall score.", "",
         "## The five judges side by side", "",
         "| Judge | Ranking gap (r) | Verdict | Exact-level gap (QWK) | QWK gap, calibrated (registered / matched) | True-score r (single grader .76) | Cost per 1,000 essays | Seconds per essay |",
         "|---|---|---|---|---|---|---|---|"]
    for r in models.itertuples():
        cost = f"${r.cost_per_1000:.2f}" if r.cost_per_1000 > 0 else "$0 (local)"
        secs = f"{r.seconds_per_essay:.1f} (host's Mac)" if not np.isnan(r.seconds_per_essay) else "batch (not timed)"
        L.append(f"| {r.judge} | {r.r_gap:+.3f} | {r.r_verdict} | {r.qwk_gap:+.3f} | {r.qwk_gap_calibrated:+.3f} / "
                 f"{r.qwk_gap_matched:+.3f} | {r.true_r:.2f} | {cost} | {secs} |")
    L += ["", "## Step-ups in model size: gain in correlation with the graders' average (Overall)", "",
          "| Step | Gain in r | 95% interval |", "|---|---|---|"]
    for r in steps.itertuples():
        L.append(f"| {r.step} | {r.r_gain:+.3f} | {r.lo:+.3f} to {r.hi:+.3f} |")
    L += ["", "## Sonnet: what helps (same essays, plain run vs the condition)", ""]
    for name in cond.condition.unique():
        s = cond[cond.condition == name]
        L += [f"### {name} ({int(s.essays.iloc[0])} essays)", "",
              "| Score | r gap: plain → with condition | QWK gap: plain → with condition | QWK verdict with condition |",
              "|---|---|---|---|"]
        for r in s.itertuples():
            L.append(f"| {r.trait} | {r.plain_r_gap:+.3f} → {r.new_r_gap:+.3f} | {r.plain_qwk_gap:+.3f} → {r.new_qwk_gap:+.3f} | "
                     f"{r.new_qwk_verdict} |")
        L.append("")
    son = models.set_index("judge").loc["sonnet"]
    L += ["### calibrated (all 2,518 essays; from rq1-report.md)", "",
          f"Overall QWK gap: plain {son.qwk_gap:+.3f} → registered fit {son.qwk_gap_calibrated:+.3f}, "
          f"matched {son.qwk_gap_matched:+.3f}. Correlation is unchanged by calibration (a straight line)."]
    (RESULTS / "rq7-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

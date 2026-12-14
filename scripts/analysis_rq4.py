"""Step 8, RQ4: consistency. Does re-running an AI change its scores less than switching human graders?

Data: the repeat-run essays (test set). Sonnet: 300 essays x 3 runs, plus 1 run with a second prompt
wording. Haiku, Opus, Fable, Qwen: 100 of those essays x 3 runs (Qwen at temperature 0, so this also checks
that it really repeats). Run 1 is the main run; runs 2-3 are the repeat files.

For each judge and score:
  - How often the score changes: share of essays where two runs differ, and the mean absolute
    difference between two runs, against the same for the two human graders on the same essays.
    H4 (prediction): re-running changes scores less than switching graders. 95% bootstrap interval of
    the difference (by essay, 2,000 draws).
  - Generalizability study (essay x run, crossed): variance from essays, from runs (a run that's harsher
    overall) and leftover noise. G = share of score variance due to real essay differences, for one run.
    Humans: the same idea for one grader (graders nested in essays: one-way ICC).
  - Sonnet only: second wording. Agreement between run 1 and run 2 (same wording) vs run 1 and the
    second wording, and the mean shift the wording causes.

Writes results/rq4-report.md and results/rq4-results.csv.
Run (from the study folder):  python scripts/analysis_rq4.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import RUNS, qwk_from_idx  # noqa: E402

RESULTS = ROOT / "results"
JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]
SEED, DRAWS = 20261210, 2000


def runs_for(judge):
    files = RUNS[judge] + [f"repeat-{judge}"]
    d = pd.concat([pd.read_csv(RESULTS / "scores" / f"{f}.csv", dtype={"item_id": str}) for f in files])
    d = d.drop_duplicates(["item_id", "repeat"])
    n = d.groupby("item_id").repeat.nunique()
    d = d[d.item_id.isin(n[n == 3].index)]
    return {t: d.pivot(index="item_id", columns="repeat", values=t) for t in TRAITS}


def g_crossed(m):
    """Essay x run, one score per cell. Returns variance components and G (relative) / Phi (absolute)."""
    m = m.to_numpy(float)
    n_p, n_r = m.shape
    grand = m.mean()
    ss_p = n_r * ((m.mean(1) - grand) ** 2).sum()
    ss_r = n_p * ((m.mean(0) - grand) ** 2).sum()
    ss_res = ((m - grand) ** 2).sum() - ss_p - ss_r
    ms_p, ms_r = ss_p / (n_p - 1), ss_r / (n_r - 1)
    ms_res = ss_res / ((n_p - 1) * (n_r - 1))
    vp, vr, ve = max((ms_p - ms_res) / n_r, 0), max((ms_r - ms_res) / n_p, 0), ms_res
    return {"var_essay": vp, "var_run": vr, "var_noise": ve,
            "G": vp / (vp + ve) if vp + ve > 0 else np.nan, "Phi": vp / (vp + vr + ve) if vp + vr + ve > 0 else np.nan}


def icc_nested(a, b):
    """Two graders per essay, different graders on different essays: one-way ICC for one grader."""
    m = np.column_stack([a, b]).astype(float)
    n = len(m)
    msb = 2 * ((m.mean(1) - m.mean()) ** 2).sum() / (n - 1)
    msw = ((m - m.mean(1, keepdims=True)) ** 2).sum() / n
    vp = max((msb - msw) / 2, 0)
    return {"var_essay": vp, "var_noise": msw, "G": vp / (vp + msw)}


def main():
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    rng = np.random.default_rng(SEED)
    rows = []
    for judge in JUDGES:
        R = runs_for(judge)
        for t in TRAITS:
            m = R[t].dropna()
            ids = m.index.intersection(humans.index[humans[f"{t}_1"].notna() & humans[f"{t}_2"].notna()])
            m = m.loc[ids]
            g1, g2 = humans.loc[ids, f"{t}_1"].to_numpy(float), humans.loc[ids, f"{t}_2"].to_numpy(float)
            runs = m.to_numpy(float)
            # all three run pairs, averaged per essay
            pair_abs = np.mean([np.abs(runs[:, i] - runs[:, j]) for i, j in ((0, 1), (0, 2), (1, 2))], axis=0)
            pair_diff = np.mean([runs[:, i] != runs[:, j] for i, j in ((0, 1), (0, 2), (1, 2))], axis=0)
            hum_abs, hum_diff = np.abs(g1 - g2), (g1 != g2).astype(float)
            gap = pair_abs - hum_abs
            boot = [gap[ix].mean() for ix in rng.integers(0, len(gap), size=(DRAWS, len(gap)))]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            gc, gh = g_crossed(m), icc_nested(g1, g2)
            rows.append({"judge": judge, "trait": t, "essays": len(ids),
                         "ai_mean_abs_change": pair_abs.mean(), "human_mean_abs_change": hum_abs.mean(),
                         "difference": gap.mean(), "diff_lo": lo, "diff_hi": hi,
                         "h4_supported": hi < 0,
                         "ai_share_changed": pair_diff.mean(), "human_share_changed": hum_diff.mean(),
                         "all_three_same": (runs.min(1) == runs.max(1)).mean(),
                         **{f"ai_{k}": v for k, v in gc.items()}, "human_G": gh["G"]})
    res = pd.DataFrame(rows)

    # Sonnet second wording
    R = runs_for("sonnet")
    w2 = pd.read_csv(RESULTS / "scores" / "repeat-sonnet-wording2.csv", dtype={"item_id": str})
    w2 = w2.drop_duplicates("item_id").set_index("item_id")
    wrows = []
    for t in TRAITS:
        ids = R[t].index.intersection(w2.index[w2[t].notna()])
        r1, r2, w = R[t].loc[ids, 1].to_numpy(int), R[t].loc[ids, 2].to_numpy(int), w2.loc[ids, t].to_numpy(int)
        wrows.append({"trait": t, "essays": len(ids),
                      "qwk_run1_run2": qwk_from_idx(r1 - 1, r2 - 1)[0], "qwk_run1_wording2": qwk_from_idx(r1 - 1, w - 1)[0],
                      "share_changed_run": (r1 != r2).mean(), "share_changed_wording": (r1 != w).mean(),
                      "mean_shift_wording": (w - r1).mean()})
    wres = pd.DataFrame(wrows)
    pd.concat([res.assign(table="consistency"), wres.assign(table="wording")]).to_csv(RESULTS / "rq4-results.csv", index=False)

    L = ["# RQ4 results: consistency", "",
         "Built by scripts/analysis_rq4.py. Repeat-run essays from the test set: Sonnet 300 essays x 3 runs; the "
         "other judges 100 of them x 3 runs. Change = mean absolute difference between two runs of the same judge "
         "(all three pairs averaged), against the difference between the two human graders on the same essays.", "",
         "## Overall score", "",
         "| Judge | Essays | Two runs differ | Two graders differ | Mean change, re-run | Mean change, switch grader | Difference (95% interval) | H4 (re-run changes less) | All 3 runs identical |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in res[res.trait == "Overall"].itertuples():
        L.append(f"| {r.judge} | {r.essays} | {r.ai_share_changed:.0%} | {r.human_share_changed:.0%} | "
                 f"{r.ai_mean_abs_change:.2f} | {r.human_mean_abs_change:.2f} | {r.difference:+.2f} ({r.diff_lo:+.2f} to {r.diff_hi:+.2f}) | "
                 f"{'supported' if r.h4_supported else 'not supported'} | {r.all_three_same:.0%} |")
    L += ["", "## All seven scores: mean change on re-run (switching graders in brackets)", "",
          "| Judge | " + " | ".join(TRAITS) + " | H4 supported (of 7) |", "|---|" + "---|" * (len(TRAITS) + 1)]
    for j in JUDGES:
        s = res[res.judge == j].set_index("trait")
        L.append(f"| {j} | " + " | ".join(f"{s.loc[t, 'ai_mean_abs_change']:.2f} ({s.loc[t, 'human_mean_abs_change']:.2f})"
                                          for t in TRAITS) + f" | {int(s.h4_supported.sum())} |")
    L += ["", "## Generalizability: share of score variance from real essay differences, one run (one grader for humans)", "",
          "G near 1 = scores mostly reflect the essay; the rest is noise. For the AI, this is the same judge run again "
          "(re-test consistency); for humans it is a different grader (so it also includes grader differences). "
          "Variance from runs (a whole run scoring higher or lower) is shown for the AI.", "",
          "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    for j in JUDGES:
        s = res[res.judge == j].set_index("trait")
        L.append(f"| {j}: G (run variance) | " + " | ".join(f"{s.loc[t, 'ai_G']:.2f} ({s.loc[t, 'ai_var_run']:.3f})" for t in TRAITS) + " |")
    s = res[res.judge == "sonnet"].set_index("trait")
    L.append("| humans, Sonnet's 300 essays: one grader | " + " | ".join(f"{s.loc[t, 'human_G']:.2f}" for t in TRAITS) + " |")
    L += ["", "## Sonnet: same prompt re-run vs a second wording of the prompt (300 essays)", "",
          "| Score | QWK run 1 vs run 2 | QWK run 1 vs second wording | Changed on re-run | Changed with new wording | Mean shift from new wording |",
          "|---|---|---|---|---|---|"]
    for r in wres.itertuples():
        L.append(f"| {r.trait} | {r.qwk_run1_run2:.3f} | {r.qwk_run1_wording2:.3f} | {r.share_changed_run:.0%} | "
                 f"{r.share_changed_wording:.0%} | {r.mean_shift_wording:+.2f} |")
    (RESULTS / "rq4-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

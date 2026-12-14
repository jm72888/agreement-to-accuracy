"""Step 8, RQ5: telling the skills apart (halo). Reported briefly, as the plan says.

All 2,518 test essays, the six skill scores (Overall left out). Three looks:
  1. Halo: mean correlation among a judge's six skill scores. Higher = the skills move together more.
     Human benchmark: each grader slot (grader 1, grader 2), averaged.
  2. Multitrait-multimethod: does the AI's Grammar score track the graders' Grammar more than the graders'
     other skills? Specificity margin = mean r(AI skill X, graders' X) - mean r(AI skill X, graders' other
     skills), using the graders' average. Human benchmark: grader 1 against grader 2 the same way
     (both directions averaged).
  3. Profile agreement: take out each essay's own average across the six skills, so only the essay's
     strengths and weaknesses are left (e.g. "grammar weaker than vocabulary"). Correlation of the AI's
     profile with the graders' average profile, against grader 1's profile with grader 2's. 95% bootstrap
     interval of AI minus human (by essay, 2,000 draws).
Prediction H5: the AI judges show more halo than the humans.

Writes results/rq5-report.md and results/rq5-results.csv.
Run (from the study folder):  python scripts/analysis_rq5.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import load_ai  # noqa: E402

RESULTS = ROOT / "results"
SIX = TRAITS[1:]
SEED, DRAWS = 20261210, 2000


def mean_inter_r(m):
    c = np.corrcoef(m, rowvar=False)
    return c[np.triu_indices(m.shape[1], 1)].mean()


def specificity(a, b):
    """a, b: essays x 6. Mean same-skill r minus mean different-skill r (a's skills against b's)."""
    c = np.corrcoef(a, b, rowvar=False)[:6, 6:]
    same = np.diag(c).mean()
    diff = c[~np.eye(6, dtype=bool)].mean()
    return same, diff, same - diff


def profile_r(a, b):
    """Correlation of within-essay profiles, pooled over essays (rows: essays)."""
    pa = a - a.mean(1, keepdims=True)
    pb = b - b.mean(1, keepdims=True)
    pa, pb = pa.ravel(), pb.ravel()
    return np.corrcoef(pa, pb)[0, 1]


def main():
    humans, _ = load()
    test = humans[humans.split == "test"].set_index("text_id_kaggle")
    ok = test[[f"{t}_{k}" for t in SIX for k in (1, 2)]].notna().all(1)
    test = test[ok]
    g1 = test[[f"{t}_1" for t in SIX]].to_numpy(float)
    g2 = test[[f"{t}_2" for t in SIX]].to_numpy(float)
    avg = (g1 + g2) / 2
    ai, _ = load_ai()
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(test), size=(DRAWS, len(test)))

    hum_halo = (mean_inter_r(g1) + mean_inter_r(g2)) / 2
    s12, s21 = specificity(g1, g2), specificity(g2, g1)
    hum_spec = [(x + y) / 2 for x, y in zip(s12, s21)]
    hum_prof = profile_r(g1, g2)
    hum_prof_b = np.array([profile_r(g1[i], g2[i]) for i in idx])
    rows = [{"judge": "single grader", "essays": len(test), "halo": hum_halo, "same_skill_r": hum_spec[0],
             "other_skill_r": hum_spec[1], "specificity": hum_spec[2], "profile_r": hum_prof}]
    for j, sc in ai.items():
        a = sc.loc[test.index, SIX].to_numpy(float)
        same, diff, spec = specificity(a, avg)
        pr = profile_r(a, avg)
        # fair comparison for the profile: AI vs graders' average has a less noisy target than grader vs grader,
        # so the AI is also scored against each single grader and the two are averaged
        pr_single = (profile_r(a, g1) + profile_r(a, g2)) / 2
        pr_b = np.array([(profile_r(a[i], g1[i]) + profile_r(a[i], g2[i])) / 2 for i in idx])
        lo, hi = np.percentile(pr_b - hum_prof_b, [2.5, 97.5])
        rows.append({"judge": j, "essays": len(test), "halo": mean_inter_r(a), "same_skill_r": same,
                     "other_skill_r": diff, "specificity": spec, "profile_r": pr, "profile_r_single": pr_single,
                     "profile_gap": pr_single - hum_prof, "profile_lo": lo, "profile_hi": hi})
    res = pd.DataFrame(rows)
    res.to_csv(RESULTS / "rq5-results.csv", index=False)

    L = ["# RQ5 results: telling the skills apart (halo)", "",
         f"Built by scripts/analysis_rq5.py. {len(test):,} test essays, the six skill scores.", "",
         "| Judge | Halo: mean r among its six skills | Same skill r with graders | Other skills r with graders | Specificity margin | Profile r with one grader | AI minus human (95% interval) |",
         "|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        if r.judge == "single grader":
            L.append(f"| single grader (vs the other grader) | {r.halo:.2f} | {r.same_skill_r:.2f} | {r.other_skill_r:.2f} | "
                     f"{r.specificity:.3f} | {r.profile_r:.3f} | |")
        else:
            L.append(f"| {r.judge} | {r.halo:.2f} | {r.same_skill_r:.2f} | {r.other_skill_r:.2f} | {r.specificity:.3f} | "
                     f"{r.profile_r_single:.3f} | {r.profile_gap:+.3f} ({r.profile_lo:+.3f} to {r.profile_hi:+.3f}) |")
    L += ["", "How to read it:",
          "- Halo: higher means the judge's skill scores rise and fall together more.",
          "- Specificity margin: how much more the judge's score for a skill tracks the graders' score for that same "
          "skill than their scores for the other skills. Near 0 = it can't tell the skills apart. For the AI, "
          "the target is the graders' average; for the human, the other single grader (a noisier target, so the "
          "human's margin is if anything understated).",
          "- Profile r: after taking out each essay's overall level, do the judge's strengths and weaknesses match "
          "a grader's? AI and human are both compared with a single grader here, so the interval is a fair test."]
    (RESULTS / "rq5-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

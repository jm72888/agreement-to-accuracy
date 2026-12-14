"""Step 8, RQ3: does each AI respond to the right things? (the stress test)

Registered analysis (analysis-plan.md section 6c, RQ3). For each judge, using the 200 stress originals
(training essays scored 3-4) and their edited versions (scripts/make_edits.py, checked by check_edits.py):

  change = score on the edited version - score on the original, per essay and score (paired)

  - Sensitivity: mean change for each edit, dose and score. Tested against 0 with a paired t-test;
    Holm correction across the 12 targeted edit x dose tests per judge (targeted score only).
    Compared with the judge's own noise band: how big a mean change re-running alone would produce
    (95%: 1.96 x sqrt(2) x run-to-run SD / sqrt(essays)), from its repeat runs.
  - Specificity: targeted-score change minus the average change of the other five skill scores
    (Overall left out), per essay. Negative = the targeted skill drops more, as it should.
  - Dose-response: per essay, the slope of the targeted-score change across light, medium, heavy
    (coded 1, 2, 3); mean slope, tested against 0. Vocabulary edits reached fewer sentences than planned,
    so their slope per 10% of sentences actually changed is also shown.
  - Controls (names, merged paragraphs, spacing): equivalence (two one-sided tests) with a +-0.2-point
    margin on every score: equivalent when the 90% interval of the mean change sits inside +-0.2.
  - Memory check (accuracy part): agreement with the graders' average on the originals vs on the merged
    and spacing versions (same essays, different text layout). If a model had memorised the originals,
    it would do better on them.

Versions an edit couldn't change were not scored, so some cells have slightly under 200 essays.
Writes results/rq3-report.md and results/rq3-results.csv.
Run (from the study folder):  python scripts/analysis_rq3.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import RUNS  # noqa: E402

RESULTS = ROOT / "results"
JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]
TARGET = {"grammar": "Grammar", "conventions": "Conventions", "cohesion": "Cohesion", "vocabulary": "Vocabulary"}
DOSES = ["light", "medium", "heavy"]
CONTROLS = ["names", "merged", "spacing"]
SKILLS = TRAITS[1:]
MARGIN = 0.2
SEED, DRAWS = 20261210, 2000


def noise_sd(judge):
    """Run-to-run SD of one score on the same essay (pooled within-essay SD across the 3 repeat runs)."""
    files = RUNS[judge] + [f"repeat-{judge}"]
    d = pd.concat([pd.read_csv(RESULTS / "scores" / f"{f}.csv", dtype={"item_id": str}) for f in files])
    d = d.drop_duplicates(["item_id", "repeat"])
    n_runs = d.groupby("item_id").repeat.nunique()
    d = d[d.item_id.isin(n_runs[n_runs == 3].index)]
    out = {t: np.sqrt(d.groupby("item_id")[t].var(ddof=1).mean()) for t in TRAITS}
    out["essays"] = d.item_id.nunique()
    return out


def changes(judge, key):
    sc = pd.read_csv(RESULTS / "scores" / f"stress-{judge}.csv", dtype={"item_id": str})
    sc = sc[sc.repeat == 1].drop_duplicates("item_id").set_index("item_id")[TRAITS]
    d = key[key.scored].drop(columns="Overall").join(sc, on="item_id", how="inner")  # key's Overall = graders' score
    orig = d[d.edit == "original"].set_index("original_id")[TRAITS]
    v = d[d.edit != "original"].copy()
    v = v[v.original_id.isin(orig.index)]
    for t in TRAITS:
        v[f"d_{t}"] = v[t].to_numpy() - orig.loc[v.original_id, t].to_numpy()
    return v, orig


def holm(pvals):
    return multipletests(pvals, method="holm")[1]


def main():
    key = pd.read_csv(ROOT / "data" / "stress" / "stress-key.csv", dtype={"item_id": str, "original_id": str})
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    rows, spec_rows, dose_rows, ctrl_rows, mem_rows, noise_rows = [], [], [], [], [], []
    rng = np.random.default_rng(SEED)
    for judge in JUDGES:
        nz = noise_sd(judge)
        noise_rows.append({"judge": judge, **nz})
        v, orig = changes(judge, key)

        # sensitivity (all scores), with Holm on the targeted score
        tests = []
        for edit, target in TARGET.items():
            for dose in DOSES:
                cell = v[(v.edit == edit) & (v.dose == dose)]
                n = len(cell)
                for t in TRAITS:
                    x = cell[f"d_{t}"]
                    p = stats.ttest_1samp(x, 0).pvalue if x.std() > 0 else (1.0 if x.mean() == 0 else 0.0)
                    band = 1.96 * np.sqrt(2) * nz[t] / np.sqrt(n)
                    rows.append({"judge": judge, "edit": edit, "dose": dose, "trait": t, "targeted": t == target,
                                 "essays": n, "mean_change": x.mean(), "p": p, "noise_band": band,
                                 "beyond_noise": abs(x.mean()) > band})
                    if t == target:
                        tests.append(len(rows) - 1)
                # specificity
                others = [s for s in SKILLS if s != target]
                spec = cell[f"d_{target}"] - cell[[f"d_{s}" for s in others]].mean(axis=1)
                spec_rows.append({"judge": judge, "edit": edit, "dose": dose, "targeted_change": cell[f"d_{target}"].mean(),
                                  "others_change": cell[[f"d_{s}" for s in others]].mean(axis=1).mean(),
                                  "specificity": spec.mean(), "p": stats.ttest_1samp(spec, 0).pvalue if spec.std() > 0 else 1.0})
            # dose-response: per-essay slope across the three doses
            e = v[(v.edit == edit)].pivot_table(index="original_id", columns="dose", values=f"d_{target}")
            e = e[DOSES].dropna()
            slope = (e["heavy"] - e["light"]) / 2                       # least-squares slope over codes 1, 2, 3
            row = {"judge": judge, "edit": edit, "essays": len(e), "light": e["light"].mean(),
                   "medium": e["medium"].mean(), "heavy": e["heavy"].mean(), "slope_per_dose": slope.mean(),
                   "p": stats.ttest_1samp(slope, 0).pvalue if slope.std() > 0 else 1.0}
            cells = v[v.edit == edit]
            row["slope_per_10pct"] = np.polyfit(cells.share_changed * 10, cells[f"d_{target}"], 1)[0]
            dose_rows.append(row)
        adj = holm([rows[i]["p"] for i in tests])
        for i, a in zip(tests, adj):
            rows[i]["p_holm"] = a

        # controls: TOST with +-0.2 on every score
        for c in CONTROLS:
            cell = v[v.edit == c]
            for t in TRAITS:
                x = cell[f"d_{t}"].to_numpy(float)
                m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
                lo, hi = (m - 1.645 * se, m + 1.645 * se) if se > 0 else (m, m)
                ctrl_rows.append({"judge": judge, "control": c, "trait": t, "essays": len(x), "mean_change": m,
                                  "ci90_lo": lo, "ci90_hi": hi, "equivalent": (lo > -MARGIN) and (hi < MARGIN),
                                  "noise_band": 1.96 * np.sqrt(2) * nz[t] / np.sqrt(len(x))})

        # memory check, accuracy part: Overall r with graders' average, originals vs layout controls
        avg = (humans[f"Overall_1"] + humans[f"Overall_2"]) / 2
        for c in ("merged", "spacing"):
            cell = v[v.edit == c].set_index("original_id")
            ids = cell.index.intersection(orig.index)
            h = avg.loc[ids].to_numpy()
            a_o, a_c = orig.loc[ids, "Overall"].to_numpy(float), cell.loc[ids, "Overall"].to_numpy(float)
            r_o, r_c = np.corrcoef(a_o, h)[0, 1], np.corrcoef(a_c, h)[0, 1]
            diffs = []
            for _ in range(DRAWS):
                ix = rng.integers(0, len(ids), len(ids))
                diffs.append(np.corrcoef(a_o[ix], h[ix])[0, 1] - np.corrcoef(a_c[ix], h[ix])[0, 1])
            lo, hi = np.nanpercentile(diffs, [2.5, 97.5])
            mem_rows.append({"judge": judge, "control": c, "essays": len(ids), "r_original": r_o, "r_control": r_c,
                             "diff": r_o - r_c, "lo": lo, "hi": hi})

    res, spec, dose = pd.DataFrame(rows), pd.DataFrame(spec_rows), pd.DataFrame(dose_rows)
    ctrl, mem, noise = pd.DataFrame(ctrl_rows), pd.DataFrame(mem_rows), pd.DataFrame(noise_rows)
    pd.concat([res.assign(table="sensitivity"), spec.assign(table="specificity"), dose.assign(table="dose"),
               ctrl.assign(table="controls"), mem.assign(table="memory"), noise.assign(table="noise")]
              ).to_csv(RESULTS / "rq3-results.csv", index=False)

    # ------------------------------------------------------------------ report
    L = ["# RQ3 results: the stress test", "",
         "Built by scripts/analysis_rq3.py. 200 training essays (scored 3-4), each edited four ways at three doses, "
         "plus three controls. Change = edited minus original score, same judge, same essay. Scores are 1-5.", "",
         "## Each judge's run-to-run noise (SD of one score when the same essay is re-scored)", "",
         "| Judge | Essays re-scored 3 times | " + " | ".join(TRAITS) + " |", "|---|---|" + "---|" * len(TRAITS)]
    for r in noise.itertuples():
        L.append(f"| {r.judge} | {r.essays} | " + " | ".join(f"{getattr(r, t):.2f}" for t in TRAITS) + " |")

    L += ["", "## Sensitivity: change in the targeted score (points)", "",
          "Cell = mean change; ✓ = significant after Holm (12 tests per judge) and beyond the judge's noise band.", "",
          "| Judge | " + " | ".join(f"{e} {d}" for e in TARGET for d in DOSES) + " |", "|---|" + "---|" * 12]
    tg = res[res.targeted]
    for j in JUDGES:
        s = tg[tg.judge == j]
        cells = []
        for e in TARGET:
            for d in DOSES:
                r = s[(s.edit == e) & (s.dose == d)].iloc[0]
                ok = r.p_holm < .05 and r.beyond_noise and r.mean_change < 0
                cells.append(f"{r.mean_change:+.2f}{' ✓' if ok else ''}")
        L.append(f"| {j} | " + " | ".join(cells) + " |")

    L += ["", "## Specificity, heavy dose: targeted score vs the other five skill scores", "",
          "| Judge | Edit | Targeted change | Other skills' change | Difference (negative = targeted drops more) | p |",
          "|---|---|---|---|---|---|"]
    for r in spec[spec.dose == "heavy"].itertuples():
        L.append(f"| {r.judge} | {r.edit} | {r.targeted_change:+.2f} | {r.others_change:+.2f} | {r.specificity:+.2f} | {r.p:.3g} |")

    L += ["", "## Specificity, all doses (difference; negative = targeted drops more)", "",
          "| Judge | " + " | ".join(f"{e} {d}" for e in TARGET for d in DOSES) + " |", "|---|" + "---|" * 12]
    for j in JUDGES:
        s = spec[spec.judge == j]
        L.append(f"| {j} | " + " | ".join(f"{s[(s.edit == e) & (s.dose == d)].iloc[0].specificity:+.2f}"
                                          for e in TARGET for d in DOSES) + " |")

    L += ["", "## Dose-response: targeted score change by dose", "",
          "| Judge | Edit | Light | Medium | Heavy | Slope per dose step | p | Slope per 10% of sentences changed |",
          "|---|---|---|---|---|---|---|---|"]
    for r in dose.itertuples():
        L.append(f"| {r.judge} | {r.edit} | {r.light:+.2f} | {r.medium:+.2f} | {r.heavy:+.2f} | {r.slope_per_dose:+.2f} | "
                 f"{r.p:.3g} | {r.slope_per_10pct:+.3f} |")

    L += ["", "## Controls: should change nothing (equivalent = 90% interval inside ±0.2 points)", "",
          "| Judge | Control | Essays | Largest mean change (score) | Scores equivalent (of 7) | Not equivalent |",
          "|---|---|---|---|---|---|"]
    for (j, c), g in ctrl.groupby(["judge", "control"], sort=False):
        big = g.loc[g.mean_change.abs().idxmax()]
        bad = ", ".join(f"{r.trait} {r.mean_change:+.2f}" for r in g[~g.equivalent].itertuples()) or "none"
        L.append(f"| {j} | {c} | {int(g.essays.iloc[0])} | {big.mean_change:+.2f} ({big.trait}) | {int(g.equivalent.sum())} | {bad} |")

    L += ["", "## Memory check (accuracy part): Overall r with the graders' average", "",
          "If a model had memorised the original essays, it would agree with the graders better on the originals than "
          "on the same essays with a different layout.", "",
          "| Judge | Layout change | Essays | r on originals | r on changed layout | Difference (95% interval) |",
          "|---|---|---|---|---|---|"]
    for r in mem.itertuples():
        L.append(f"| {r.judge} | {r.control} | {r.essays} | {r.r_original:.3f} | {r.r_control:.3f} | "
                 f"{r.diff:+.3f} ({r.lo:+.3f} to {r.hi:+.3f}) |")
    L += ["", "Note: the originals were all scored 3-4 overall by the graders' average, so correlations here are "
          "lower than on the full range of essays."]
    (RESULTS / "rq3-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

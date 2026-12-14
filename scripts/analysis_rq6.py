"""Step 8, RQ6: fairness. Is each AI's error bigger for some student groups than a single human grader's?

Rule (plan): the measure is the AI's ERROR by group, never the groups' average scores, which can differ for
real reasons. Groups need 100+ test essays. The yardstick is the human graders, so this checks fairness
relative to trained-grader consensus.

ELLIPSE (main), Overall score, all 2,518 test essays. The 12 groups with 100+ test essays: male, female;
Hispanic/Latino, Asian/Pacific Islander, Black/African American, White; economically disadvantaged or not;
grades 8, 10, 11, 12. Each group is compared with all other students.

  AI gap: AI error = AI score - graders' average. Regress it on the essay's true score (Rasch ability from
  both graders, with a squared term, because the AI's harshness differs along the scale) plus a group
  indicator. The indicator's coefficient = the group gap in points, at the same true score. Robust (HC3)
  standard errors; Holm across the 12 groups per judge.

  Human gap (the comparison; operationalised 2026-12-11 before any AI fairness result was looked at): the
  same model for each individual grader, on every essay they graded (train + test, for enough essays):
  grader error = their score - the other grader's score, controlled for the essay's Rasch ability built
  from the other grader only (so the grader's own score isn't on both sides). Graders with 30+ essays
  inside and outside the group are used. H6 holds for a group when the AI's gap is no bigger (in absolute
  size) than the 90th percentile of the individual graders' gaps.

PERSUADE (check): AI score - final score, by English-learner status, disability, gender, race/ethnicity and
economic status (groups with 100+ in the sample), weighted back to the full set, controlling for the final
score. No individual grader scores exist there, so there's no human comparison, and controlling for a
single (adjudicated) score only partly removes real level differences: read these as descriptive.
Sensitivity (added 2026-12-11, after the PERSUADE gaps were seen, so labelled exploratory): the same gap
corrected for measurement error in the final score (errors-in-variables regression of the AI score on the
final score and the group), assuming the final score's reliability is .86 (two graders at r = .75,
Spearman-Brown) or, more cautiously, .75 (one grader). A lower reliability means a bigger correction.

Writes results/rq6-report.md and results/rq6-results.csv.
Run (from the study folder):  python scripts/analysis_rq6.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import load  # noqa: E402
from analysis_rq1 import load_ai  # noqa: E402

RESULTS = ROOT / "results"
MIN_GROUP, MIN_GRADER = 100, 30
GROUPS = [("gender", "Male"), ("gender", "Female"),
          ("race_ethnicity", "Hispanic/Latino"), ("race_ethnicity", "Asian/Pacific Islander"),
          ("race_ethnicity", "Black/African American"), ("race_ethnicity", "White"),
          ("SES", "Economically disadvantaged"), ("SES", "Not economically disadvantaged"),
          ("grade", 8), ("grade", 10), ("grade", 11), ("grade", 12)]
P_GROUPS = [("ell_status", "Yes"), ("ell_status", "No"),
            ("student_disability_status", "Identified as having disability"),
            ("student_disability_status", "Not identified as having disability"),
            ("gender", "M"), ("gender", "F"),
            ("race_ethnicity", "White"), ("race_ethnicity", "Hispanic/Latino"), ("race_ethnicity", "Black/African American"),
            ("economically_disadvantaged", "Economically disadvantaged"),
            ("economically_disadvantaged", "Not economically disadvantaged")]
P_JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]


def group_gap(err, ability, member, weights=None):
    X = sm.add_constant(np.column_stack([ability, ability ** 2, member.astype(float)]))
    model = sm.WLS(err, X, weights=weights) if weights is not None else sm.OLS(err, X)
    fit = model.fit(cov_type="HC3")
    return fit.params[3], fit.bse[3], fit.pvalues[3]


def eiv_gap(y, f, member, w, reliability):
    """Group coefficient from regressing y on [1, f, member], correcting for error in f.
    Error variance of f = (1 - reliability) x its variance; removed from the f-f moment (method of moments)."""
    w = w / w.sum()
    X = np.column_stack([np.ones_like(f), f, member.astype(float)])
    XtX = (X * w[:, None]).T @ X
    fm = (w * f).sum()
    err_var = (1 - reliability) * (w * (f - fm) ** 2).sum()
    XtX[1, 1] -= err_var
    return np.linalg.solve(XtX, (X * w[:, None]).T @ y)[2]


def main():
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    theta = pd.read_csv(RESULTS / "rasch-essays.csv", dtype={"text_id_kaggle": str}).set_index("text_id_kaggle")
    test = humans[(humans.split == "test") & humans.Overall_1.notna() & humans.Overall_2.notna()]
    for col, val in GROUPS:
        assert (test[col] == val).sum() >= MIN_GROUP, (col, val)

    # human graders: one row per grader-essay
    slots = []
    for s, o in ((1, 2), (2, 1)):
        part = humans[humans[f"Overall_{s}"].notna() & humans[f"Overall_{o}"].notna()]
        slots.append(pd.DataFrame({"grader": part[f"Rater_{s}"], "err": part[f"Overall_{s}"] - part[f"Overall_{o}"],
                                   "ability": theta.loc[part.index, f"theta_without_grader_{s}"].to_numpy(),
                                   **{c: part[c] for c in ("gender", "race_ethnicity", "SES", "grade")}}))
    hs = pd.concat(slots)

    ai, _ = load_ai()
    avg = (test.Overall_1 + test.Overall_2) / 2
    ab = theta.loc[test.index, "theta"].to_numpy()
    rows, hum_rows = [], []
    for col, val in GROUPS:
        # human reference distribution
        gaps = []
        for g, d in hs.groupby("grader"):
            m = (d[col] == val).to_numpy()
            if m.sum() >= MIN_GRADER and (~m).sum() >= MIN_GRADER:
                gaps.append(group_gap(d.err.to_numpy(float), d.ability.to_numpy(), m)[0])
        gaps = np.abs(np.array(gaps))
        hum_rows.append({"group": f"{col}: {val}", "graders": len(gaps), "median_abs_gap": np.median(gaps),
                         "p90_abs_gap": np.percentile(gaps, 90), "max_abs_gap": gaps.max()})
    hum = pd.DataFrame(hum_rows).set_index("group")
    for j, sc in ai.items():
        err = sc.loc[test.index, "Overall"].to_numpy(float) - avg.to_numpy()
        part = []
        for col, val in GROUPS:
            gap, se, p = group_gap(err, ab, (test[col] == val).to_numpy())
            name = f"{col}: {val}"
            part.append({"judge": j, "group": name, "n": int((test[col] == val).sum()), "gap": gap, "se": se, "p": p,
                         "human_p90": hum.loc[name, "p90_abs_gap"]})
        adj = multipletests([r["p"] for r in part], method="holm")[1]
        for r, a in zip(part, adj):
            r["p_holm"] = a
            r["h6_holds"] = abs(r["gap"]) <= r["human_p90"]
        rows += part
    res = pd.DataFrame(rows)

    # PERSUADE
    ps = pd.read_csv(ROOT / "data" / "samples" / "persuade.csv").set_index("text_id_kaggle")
    p_rows = []
    for j in P_JUDGES:
        sc = pd.read_csv(RESULTS / "scores" / f"persuade-{j}.csv", dtype={"item_id": str})
        sc = sc[sc.repeat == 1].drop_duplicates("item_id").set_index("item_id").Holistic
        d = ps.assign(ai=sc.reindex(ps.index)).dropna(subset=["ai"])
        err = (d.ai - d.human_score).to_numpy(float)
        part = []
        for col, val in P_GROUPS:
            known = d[col].notna().to_numpy()
            m = (d[col] == val).to_numpy()
            if m.sum() < MIN_GROUP:
                continue
            X = sm.add_constant(np.column_stack([d.human_score.to_numpy(float)[known], m[known].astype(float)]))
            fit = sm.WLS(err[known], X, weights=d.weight.to_numpy()[known]).fit(cov_type="HC3")
            fk, mk, wk = d.human_score.to_numpy(float)[known], m[known], d.weight.to_numpy()[known]
            yk = d.ai.to_numpy(float)[known]
            part.append({"judge": j, "group": f"{col}: {val}", "n": int(m.sum()), "gap": fit.params[2],
                         "se": fit.bse[2], "p": fit.pvalues[2],
                         "gap_rel86": eiv_gap(yk, fk, mk, wk, 0.857), "gap_rel75": eiv_gap(yk, fk, mk, wk, 0.75)})
        adj = multipletests([r["p"] for r in part], method="holm")[1]
        for r, a in zip(part, adj):
            r["p_holm"] = a
        p_rows += part
    pres = pd.DataFrame(p_rows)
    pd.concat([res.assign(table="ellipse"), hum.reset_index().assign(table="human_reference"),
               pres.assign(table="persuade")]).to_csv(RESULTS / "rq6-results.csv", index=False)

    L = ["# RQ6 results: fairness", "",
         "Built by scripts/analysis_rq6.py. The measure is each judge's error by group (not the group's average score), "
         "at the same true score. Gap in points on the 1-5 scale: positive = the AI scores this group higher, "
         "relative to the graders, than other students with the same true score.", "",
         "## ELLIPSE, Overall score: group gap in points (* = significant after Holm; ✗ = bigger than 90% of individual graders' gaps)", "",
         "| Group | Test essays | " + " | ".join(ai) + " | Human graders: median / 90th percentile of absolute gap (graders) |",
         "|---|---|" + "---|" * len(ai) + "---|"]
    for col, val in GROUPS:
        name = f"{col}: {val}"
        cells = []
        for j in ai:
            r = res[(res.judge == j) & (res.group == name)].iloc[0]
            cells.append(f"{r.gap:+.2f}{'*' if r.p_holm < .05 else ''}{' ✗' if not r.h6_holds else ''}")
        h = hum.loc[name]
        n = int((test[col] == val).sum())
        L.append(f"| {name} | {n} | " + " | ".join(cells) + f" | {h.median_abs_gap:.2f} / {h.p90_abs_gap:.2f} ({int(h.graders)}) |")
    L += ["", "| Judge | Groups where H6 holds (of 12) | Groups with a significant gap after Holm |", "|---|---|---|"]
    for j in ai:
        s = res[res.judge == j]
        sig = ", ".join(f"{r.group} {r.gap:+.2f}" for r in s[s.p_holm < .05].itertuples()) or "none"
        L.append(f"| {j} | {int(s.h6_holds.sum())} | {sig} |")
    L += ["", "Human reference: each grader's own gap, from their score minus the other grader's, on every essay they "
          "graded (train and test), controlling for the essay's ability built from the other grader. A grader needs "
          f"{MIN_GRADER}+ essays inside and outside the group.", "",
          "## PERSUADE check: group gap in points (AI minus final score, weighted, controlling for the final score; * = significant after Holm)", "",
          "Descriptive only: no individual grader scores, so no human comparison, and a single final score only partly "
          "controls for real level differences.", "",
          "| Group | Essays in sample | " + " | ".join(P_JUDGES) + " |", "|---|---|" + "---|" * len(P_JUDGES)]
    for g in pres.group.unique():
        s = pres[pres.group == g].set_index("judge")
        L.append(f"| {g} | {int(s.n.iloc[0])} | " + " | ".join(
            f"{s.loc[j, 'gap']:+.2f}{'*' if s.loc[j, 'p_holm'] < .05 else ''}" for j in P_JUDGES) + " |")
    L += ["", "### Sensitivity (exploratory): the same PERSUADE gaps corrected for error in the final score", "",
          "Controlling for a score that has measurement error under-corrects for real level differences between "
          "groups, which can make a lower-scoring group look under-scored. This corrects for that, assuming the final "
          "score's reliability is .86 (two graders, Spearman-Brown from r = .75) or .75 (one grader; bigger correction).", "",
          "| Group | " + " | ".join(f"{j}: as run / rel .86 / rel .75" for j in P_JUDGES) + " |",
          "|---|" + "---|" * len(P_JUDGES)]
    for g in pres.group.unique():
        if not g.endswith((": Yes", "Identified as having disability", ": Economically disadvantaged", ": M",
                           ": Black/African American", ": Hispanic/Latino")):
            continue
        s_ = pres[pres.group == g].set_index("judge")
        L.append(f"| {g} | " + " | ".join(f"{s_.loc[j, 'gap']:+.2f} / {s_.loc[j, 'gap_rel86']:+.2f} / {s_.loc[j, 'gap_rel75']:+.2f}"
                                          for j in P_JUDGES) + " |")
    (RESULTS / "rq6-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

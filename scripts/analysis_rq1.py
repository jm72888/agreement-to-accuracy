"""Step 8, RQ1: does each AI agree with trained graders as well as trained graders agree with each other?

The registered test (analysis-plan.md section 6c), for each AI judge and each of the seven scores:

    gap = (the AI's mean agreement with grader 1 and grader 2) - (grader 1's agreement with grader 2)

This equals the average of the two directions (AI vs grader 1 as predictors of grader 2, and AI vs
grader 2 as predictors of grader 1), so neither grader is the referee. Computed for correlation (r) and
quadratic weighted kappa (QWK). 95% paired bootstrap interval, 2,000 draws, resampling essays with all
three scores kept together. Verdict:
    whole interval above 0          -> more accurate than a second human
    whole interval below 0          -> less accurate
    whole interval inside -0.05..+0.05 -> as good as (equivalent)
    otherwise                       -> inconclusive
Also reported (section 6c and "Applies to all questions"):
    - industry check: AI-human QWK no more than 0.10 below human-human QWK (Williamson, Xi & Breyer, 2012)
    - plain agreement: the AI with each grader, and with the two graders' average
    - true-score correlation: AI vs a single human, each against the score two graders share
      (mean AI-grader r divided by sqrt(r between graders); a single grader's is sqrt(r between graders))
    - two dumb baselines: always the most common score; a score from essay length alone (fitted on
      training essays only)
    - scale use: spread of each judge's scores against a single grader's
    - robustness: everything rerun without the essays with a 2-point gap between graders on any score
      (293 test essays; the plan's "742" counted training and test essays together)
    - inclusion: a run is used only if 95%+ of its scores are usable
    - calibrated condition (plan section 5, condition 4; following Rangel & Davalos, 2026): for each
      judge and each score, a straight line fitted on the 100 calibration essays (train set) maps the
      AI's score onto the graders' average; the line is then applied to the test essays. A straight
      line with a positive slope can't change a correlation, so calibration can only move QWK, the
      exact-level measure. Reported separately and labelled as calibrated.
      Added 2026-12-10 (exploratory, not registered): a least-squares line pulls every prediction
      toward the middle (its slope is shrunk by the AI-grader correlation), which squeezes scores
      into 3 and can lower QWK. So a second version, "matched", also maps each judge's scores onto
      the graders' scale by matching the mean and spread (linear equating) on the same 100 essays.

Data: all 2,518 usable test essays; repeat 1 of each judge's main run (Opus and Fable: core + rest).

Writes results/rq1-report.md and results/rq1-results.csv.
Run (from the study folder):  python scripts/analysis_rq1.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402

RESULTS = ROOT / "results"
SEED = 20261210
DRAWS = 2000
MARGIN = 0.05
N_GAP = None  # test essays with a 2-point grader gap on any score (set in main)
ETS = 0.10
RUNS = {"sonnet": ["main-sonnet"], "haiku": ["main-haiku"], "opus": ["core-opus", "rest-opus"],
        "fable": ["core-fable", "rest-fable"], "qwen": ["main-qwen"]}
W = (np.subtract.outer(np.arange(5), np.arange(5)) ** 2) / 16.0


# ----------------------------------------------------------------------------- measures

def qwk_from_idx(a, b):
    """QWK for two integer arrays coded 0-4. Works on 2-D arrays (one row per bootstrap draw)."""
    a, b = np.atleast_2d(a), np.atleast_2d(b)
    n = a.shape[1]
    obs = np.zeros((a.shape[0], 25))
    np.add.at(obs, (np.arange(a.shape[0])[:, None], a * 5 + b), 1)
    obs = obs.reshape(-1, 5, 5)
    exp = obs.sum(2)[:, :, None] * obs.sum(1)[:, None, :] / n
    num = (W * obs).sum((1, 2))
    den = (W * exp).sum((1, 2))
    return np.where(den > 0, 1 - num / np.where(den > 0, den, 1), 0.0)


def corr_rows(a, b):
    """Pearson r along the last axis (one row per bootstrap draw). 0 if a score never varies."""
    a, b = np.atleast_2d(a).astype(float), np.atleast_2d(b).astype(float)
    a = a - a.mean(1, keepdims=True)
    b = b - b.mean(1, keepdims=True)
    den = np.sqrt((a * a).sum(1) * (b * b).sum(1))
    return np.where(den > 0, (a * b).sum(1) / np.where(den > 0, den, 1), 0.0)


def gap_stats(ai, g1, g2, idx=None):
    """r and QWK gaps (AI mean agreement minus grader-grader agreement). idx: bootstrap index rows."""
    if idx is not None:
        ai, g1, g2 = ai[idx], g1[idx], g2[idx]
    out = {}
    def as_score(x):  # QWK needs whole scores; the length baseline's prediction is rounded only here
        return np.clip(np.rint(x), 1, 5).astype(int)

    for name, f in (("r", corr_rows), ("qwk", lambda x, y: qwk_from_idx(as_score(x) - 1, as_score(y) - 1))):
        a1, a2, hh = f(ai, g1), f(ai, g2), f(g1, g2)
        out[name] = {"ai_g1": a1, "ai_g2": a2, "hh": hh, "gap": (a1 + a2) / 2 - hh}
    return out


def verdict(lo, hi):
    if lo > 0:
        return "more accurate"
    if hi < 0:
        return "less accurate"
    if lo >= -MARGIN and hi <= MARGIN:
        return "as good as"
    return "inconclusive"


# ----------------------------------------------------------------------------- data

def load_ai():
    frames, inclusion = {}, []
    for judge, runs in RUNS.items():
        d = pd.concat([pd.read_csv(RESULTS / "scores" / f"{r}.csv", dtype={"item_id": str}) for r in runs])
        d = d[d.repeat == 1].drop_duplicates("item_id")
        ok = d[TRAITS].notna().all(1) if "ok" not in d else d.ok.astype(bool)
        inclusion.append({"judge": judge, "scored": len(d), "usable": int(ok.sum())})
        frames[judge] = d[ok].set_index("item_id")[TRAITS].astype(int)
    return frames, pd.DataFrame(inclusion)


def calibrate(humans, judges, method="fit"):
    """Fit, for each judge and score, graders' average = a + b * AI score on the 100 calibration
    essays, then apply it to the AI's test scores. Kept unrounded (rounded to 1-5 only for QWK and
    scale use, like the length baseline). Returns the calibrated scores and a table of the lines."""
    calib_ids = pd.read_csv(ROOT / "data" / "samples" / "calibration.csv").text_id_kaggle
    out, lines = {}, []
    for judge, test_scores in judges.items():
        c = pd.read_csv(RESULTS / "scores" / f"calib-{judge}.csv", dtype={"item_id": str})
        c = c[c.repeat == 1].drop_duplicates("item_id").set_index("item_id")
        c = c.loc[c.index.isin(calib_ids)]
        cal = pd.DataFrame(index=test_scores.index)
        for t in TRAITS:
            both = c[t].notna() & humans.loc[c.index, f"{t}_1"].notna() & humans.loc[c.index, f"{t}_2"].notna()
            x = c.loc[both, t].astype(float)
            y = (humans.loc[x.index, f"{t}_1"] + humans.loc[x.index, f"{t}_2"]) / 2
            if method == "fit":     # registered: least-squares line
                slope, icept = np.polyfit(x, y, 1)
            else:                   # exploratory: match mean and SD to a single grader's
                single = pd.concat([humans.loc[x.index, f"{t}_1"], humans.loc[x.index, f"{t}_2"]])
                slope = single.std(ddof=1) / x.std(ddof=1)
                icept = single.mean() - slope * x.mean()
            cal[t] = icept + slope * test_scores[t]
            lines.append({"method": method, "judge": judge, "trait": t, "essays": int(both.sum()),
                          "intercept": icept, "slope": slope})
        out[judge] = cal
    return out, pd.DataFrame(lines)


def length_baseline(humans):
    """Score from essay length alone: a straight line fitted on training essays (word count -> each
    score), applied to test essays. Kept unrounded, so its correlation is the length-score
    correlation; rounded to 1-5 only for QWK and scale use."""
    words = humans.full_text.str.split().str.len()
    train, test = humans.split == "train", humans.split == "test"
    out = pd.DataFrame(index=humans.index[test])
    for t in TRAITS:
        slope, icept = np.polyfit(words[train], humans.loc[train, t], 1)
        out[t] = icept + slope * words[test]
    return out


# ----------------------------------------------------------------------------- analysis

def analyse(h, judges, label, rng_seed=SEED):
    rows = []
    for t in TRAITS:
        ok = h[f"{t}_1"].notna() & h[f"{t}_2"].notna()
        g1 = h.loc[ok, f"{t}_1"].astype(int).to_numpy()
        g2 = h.loc[ok, f"{t}_2"].astype(int).to_numpy()
        ids = h.index[ok]
        rng = np.random.default_rng(rng_seed)
        idx = rng.integers(0, len(ids), size=(DRAWS, len(ids)))
        for judge, scores in judges.items():
            common = ids.isin(scores.index)
            ai = scores.reindex(ids[common])[t].to_numpy()
            ai_whole = np.clip(np.rint(ai), 1, 5)
            a_g1, a_g2 = g1[common], g2[common]
            sub_idx = idx if common.all() else np.random.default_rng(rng_seed).integers(
                0, common.sum(), size=(DRAWS, common.sum()))
            point = gap_stats(ai, a_g1, a_g2)
            boot = gap_stats(ai, a_g1, a_g2, sub_idx)
            row = {"sample": label, "trait": t, "judge": judge, "essays": int(common.sum())}
            for m in ("r", "qwk"):
                lo, hi = np.percentile(boot[m]["gap"], [2.5, 97.5])
                p = point[m]
                row.update({f"{m}_ai_g1": p["ai_g1"][0], f"{m}_ai_g2": p["ai_g2"][0], f"{m}_hh": p["hh"][0],
                            f"{m}_ai_mean": (p["ai_g1"][0] + p["ai_g2"][0]) / 2, f"{m}_gap": p["gap"][0],
                            f"{m}_lo": lo, f"{m}_hi": hi, f"{m}_verdict": verdict(lo, hi)})
            row["ets_pass"] = row["qwk_gap"] >= -ETS
            hh = row["r_hh"]
            row["true_r_ai"] = row["r_ai_mean"] / np.sqrt(hh) if hh > 0 else np.nan
            row["true_r_human"] = np.sqrt(hh) if hh > 0 else np.nan
            avg = (a_g1 + a_g2) / 2
            row["r_ai_avg"] = corr_rows(ai, avg)[0]
            row["ai_mean"], row["human_mean"] = ai_whole.mean(), avg.mean()
            row["ai_sd"], row["human_sd"] = ai_whole.std(ddof=1), np.concatenate([a_g1, a_g2]).std(ddof=1)
            for k in range(1, 6):
                row[f"ai_share_{k}"] = (ai_whole == k).mean()
                row[f"human_share_{k}"] = np.concatenate([a_g1, a_g2]).__eq__(k).mean()
            rows.append(row)
    return pd.DataFrame(rows)


def fmt(v, d=2):
    return f"{v:+.{d}f}" if isinstance(v, float) else str(v)


def write_report(res, incl, cal_lines):
    main = res[res["sample"] == "all"]
    cal = res[res["sample"] == "calibrated"]
    mat = res[res["sample"] == "matched"]
    rob = res[res["sample"] == "robust"]
    o = main[main.trait == "Overall"].set_index("judge")
    lines = ["# RQ1 results: AI vs a second trained grader (ELLIPSE test essays)", "",
             "Built by scripts/analysis_rq1.py, following analysis-plan.md section 6c. Gap = the AI's mean "
             "agreement with the two graders minus the graders' agreement with each other. 95% bootstrap "
             f"interval ({DRAWS} draws, by essay). Verdict margin ±{MARGIN}.", "",
             "## Inclusion (a run needs 95%+ usable scores)", "",
             "| Judge | Scored | Usable | Share | Included |", "|---|---|---|---|---|"]
    for r in incl.itertuples():
        share = r.usable / r.scored
        lines.append(f"| {r.judge} | {r.scored} | {r.usable} | {share:.1%} | {'yes' if share >= .95 else 'no'} |")
    for m, name in (("r", "Correlation"), ("qwk", "QWK")):
        lines += ["", f"## Overall score: {name}", "",
                  f"| Judge | AI with grader 1 | AI with grader 2 | Grader 1 with grader 2 | Gap | 95% interval | Verdict |",
                  "|---|---|---|---|---|---|---|"]
        for j, r in o.iterrows():
            lines.append(f"| {j} | {r[f'{m}_ai_g1']:.3f} | {r[f'{m}_ai_g2']:.3f} | {r[f'{m}_hh']:.3f} | "
                         f"{r[f'{m}_gap']:+.3f} | {r[f'{m}_lo']:+.3f} to {r[f'{m}_hi']:+.3f} | {r[f'{m}_verdict']} |")
    lines += ["", "## All seven scores: QWK gap (verdict)", "",
              "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    for j in main.judge.unique():
        cells = []
        for t in TRAITS:
            r = main[(main.judge == j) & (main.trait == t)].iloc[0]
            cells.append(f"{r.qwk_gap:+.2f} ({r.qwk_verdict})")
        lines.append(f"| {j} | " + " | ".join(cells) + " |")
    lines += ["", "## All seven scores: correlation gap (verdict)", "",
              "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    for j in main.judge.unique():
        cells = []
        for t in TRAITS:
            r = main[(main.judge == j) & (main.trait == t)].iloc[0]
            cells.append(f"{r.r_gap:+.2f} ({r.r_verdict})")
        lines.append(f"| {j} | " + " | ".join(cells) + " |")
    lines += ["", "## Industry check (QWK no more than 0.10 below human-human), Overall and all seven", "",
              "| Judge | Overall QWK gap | Passes on Overall | Scores passing (of 7) |", "|---|---|---|---|"]
    for j in main.judge.unique():
        s = main[main.judge == j]
        ov = s[s.trait == "Overall"].iloc[0]
        lines.append(f"| {j} | {ov.qwk_gap:+.3f} | {'yes' if ov.ets_pass else 'no'} | {int(s.ets_pass.sum())} |")
    lines += ["", "## True-score correlation, Overall (AI vs a single grader)", "",
              "| Judge | AI with true score | Single grader with true score | AI with the graders' average |",
              "|---|---|---|---|"]
    for j, r in o.iterrows():
        lines.append(f"| {j} | {r.true_r_ai:.3f} | {r.true_r_human:.3f} | {r.r_ai_avg:.3f} |")
    lines += ["", "## Uto's ceilings, Overall (Uto, 2026)", "",
              "With graders this noisy, no judge can agree with a single grader perfectly. Best possible agreement "
              "with one grader = sqrt(grader-grader agreement); a judge exactly as good as a human reaches the "
              "grader-grader agreement itself. Share of ceiling = AI's agreement / best possible.", "",
              "| Judge | Measure | AI with one grader | Human level | Best possible | AI's share of best possible |",
              "|---|---|---|---|---|---|"]
    for j, r in o.iterrows():
        for m in ("r", "qwk"):
            best = np.sqrt(r[f"{m}_hh"])
            lines.append(f"| {j} | {'QWK' if m == 'qwk' else 'r'} | {r[f'{m}_ai_mean']:.3f} | {r[f'{m}_hh']:.3f} | "
                         f"{best:.3f} | {r[f'{m}_ai_mean'] / best:.0%} |")
    lines += ["", "## Scale use, Overall", "",
              "| Judge | Mean (graders' mean) | SD (single grader SD) | Share 1 / 2 / 3 / 4 / 5 |", "|---|---|---|---|"]
    for j, r in o.iterrows():
        shares = " / ".join(f"{r[f'ai_share_{k}']:.0%}" for k in range(1, 6))
        lines.append(f"| {j} | {r.ai_mean:.2f} ({r.human_mean:.2f}) | {r.ai_sd:.2f} ({r.human_sd:.2f}) | {shares} |")
    hs = " / ".join(f"{o.iloc[0][f'human_share_{k}']:.0%}" for k in range(1, 6))
    lines.append(f"| single grader | | | {hs} |")
    ro = rob[rob.trait == "Overall"].set_index("judge")
    lines += ["", f"## Robustness: without the {N_GAP} test essays with a 2-point grader gap on any score (Overall)", "",
              "| Judge | Essays | r gap (interval) verdict | QWK gap (interval) verdict |", "|---|---|---|---|"]
    for j, r in ro.iterrows():
        lines.append(f"| {j} | {r.essays} | {r.r_gap:+.3f} ({r.r_lo:+.3f} to {r.r_hi:+.3f}) {r.r_verdict} | "
                     f"{r.qwk_gap:+.3f} ({r.qwk_lo:+.3f} to {r.qwk_hi:+.3f}) {r.qwk_verdict} |")
    oc = cal[cal.trait == "Overall"].set_index("judge")
    lines += ["", "## Calibrated condition (labelled: the AI's harshness is corrected here)", "",
              "Each judge's scores are mapped onto the graders' scale with a straight line fitted on the 100 "
              "calibration essays (train set), then applied to the test essays. A straight line can't change "
              "a correlation, so the r results above stand; only QWK (exact level) can move.", "",
              "### Overall score: QWK before and after calibration", "",
              "| Judge | QWK gap before | QWK gap calibrated (interval) | Verdict calibrated | Industry check calibrated |",
              "|---|---|---|---|---|"]
    for j, r in oc.iterrows():
        before = o.loc[j, "qwk_gap"]
        lines.append(f"| {j} | {before:+.3f} | {r.qwk_gap:+.3f} ({r.qwk_lo:+.3f} to {r.qwk_hi:+.3f}) | "
                     f"{r.qwk_verdict} | {'pass' if r.ets_pass else 'fail'} |")
    lines += ["", "### All seven scores: calibrated QWK gap (verdict)", "",
              "| Judge | " + " | ".join(TRAITS) + " | Industry check (of 7) |", "|---|" + "---|" * (len(TRAITS) + 1)]
    for j in cal.judge.unique():
        s_ = cal[cal.judge == j]
        cells = [f"{s_[s_.trait == t].iloc[0].qwk_gap:+.2f} ({s_[s_.trait == t].iloc[0].qwk_verdict})" for t in TRAITS]
        lines.append(f"| {j} | " + " | ".join(cells) + f" | {int(s_.ets_pass.sum())} |")
    lines += ["", "### Scale use after calibration, Overall", "",
              "| Judge | Mean (graders' mean) | SD (single grader SD) | Share 1 / 2 / 3 / 4 / 5 |", "|---|---|---|---|"]
    for j, r in oc.iterrows():
        shares = " / ".join(f"{r[f'ai_share_{k}']:.0%}" for k in range(1, 6))
        lines.append(f"| {j} | {r.ai_mean:.2f} ({r.human_mean:.2f}) | {r.ai_sd:.2f} ({r.human_sd:.2f}) | {shares} |")
    om = mat[mat.trait == "Overall"].set_index("judge")
    lines += ["", "### Exploratory: calibration that keeps the spread (\"matched\")", "",
              "Not registered (added 2026-12-10). The least-squares line pulls predictions toward the middle, "
              "so most calibrated scores land on 3. This version maps each judge's scores so their mean and "
              "spread on the 100 calibration essays match a single grader's (linear equating).", "",
              "| Judge | QWK gap: as scored | registered fit | matched (interval) | Verdict matched | Industry check matched (Overall; of 7) | Share 1 / 2 / 3 / 4 / 5 matched |",
              "|---|---|---|---|---|---|---|"]
    for j, r in om.iterrows():
        s_ = mat[mat.judge == j]
        shares = " / ".join(f"{r[f'ai_share_{k}']:.0%}" for k in range(1, 6))
        lines.append(f"| {j} | {o.loc[j, 'qwk_gap']:+.3f} | {oc.loc[j, 'qwk_gap']:+.3f} | "
                     f"{r.qwk_gap:+.3f} ({r.qwk_lo:+.3f} to {r.qwk_hi:+.3f}) | {r.qwk_verdict} | "
                     f"{'pass' if r.ets_pass else 'fail'}; {int(s_.ets_pass.sum())} | {shares} |")
    lines += ["", "#### Matched: all seven scores, QWK gap (verdict)", "",
              "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
    for j in mat.judge.unique():
        s_ = mat[mat.judge == j]
        lines.append(f"| {j} | " + " | ".join(
            f"{s_[s_.trait == t].iloc[0].qwk_gap:+.2f} ({s_[s_.trait == t].iloc[0].qwk_verdict})" for t in TRAITS) + " |")
    ov = cal_lines[(cal_lines.trait == "Overall") & (cal_lines.method == "fit")]
    lines += ["", "### The fitted lines, Overall (graders' average = intercept + slope × AI score)", "",
              "| Judge | Essays | Intercept | Slope | AI 2 becomes | AI 3 becomes | AI 4 becomes |", "|---|---|---|---|---|---|---|"]
    for r in ov.itertuples():
        lines.append(f"| {r.judge} | {r.essays} | {r.intercept:.2f} | {r.slope:.2f} | "
                     + " | ".join(f"{r.intercept + r.slope * k:.2f}" for k in (2, 3, 4)) + " |")
    (RESULTS / "rq1-report.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def main():
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    test = humans[humans.split == "test"]
    ai, incl = load_ai()
    judges = {j: s for j, s in ai.items()
              if incl.set_index("judge").loc[j, "usable"] / incl.set_index("judge").loc[j, "scored"] >= .95}
    base = length_baseline(humans)
    mode = pd.DataFrame({t: int(test[[f"{t}_1", f"{t}_2"]].stack().mode()[0]) for t in TRAITS}, index=test.index)
    judges = {**judges, "baseline: length only": base, "baseline: always most common": mode}

    gap2 = pd.concat([(test[f"{t}_1"] - test[f"{t}_2"]).abs() >= 2 for t in TRAITS], axis=1).any(axis=1)
    global N_GAP
    N_GAP = int(gap2.sum())
    print(f"Test essays: {len(test)}; with a 2-point gap on any score: {N_GAP}")
    ai_judges = {j: s for j, s in judges.items() if not j.startswith("baseline")}
    cal_scores, fit_lines = calibrate(humans, ai_judges, "fit")
    mat_scores, mat_lines = calibrate(humans, ai_judges, "matched")
    cal_lines = pd.concat([fit_lines, mat_lines])
    cal_lines.to_csv(RESULTS / "rq1-calibration-lines.csv", index=False)
    res = pd.concat([analyse(test, judges, "all"), analyse(test[~gap2], judges, "robust"),
                     analyse(test, cal_scores, "calibrated"), analyse(test, mat_scores, "matched")])
    res.to_csv(RESULTS / "rq1-results.csv", index=False)
    print(write_report(res, incl, cal_lines))


if __name__ == "__main__":
    main()

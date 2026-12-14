"""English-learner follow-up results (analysis-plan.md, RQ6, added 2026-12-11; exploratory).

Part 1, more essays: the English-learner gap on the PERSUADE training-half sample (177 English learners,
350 others), and pooled with the test half (with a half indicator).
Part 2, fix-the-errors: the gap on Sonnet-corrected copies of the 475 test-half essays vs the originals.

The gap = AI score minus human final score for English learners vs others at the same final score
(weighted least squares, HC3), as in RQ6. 95% bootstrap intervals: 2,000 draws, by essay within stratum.
Measurement-error-corrected versions (final-score reliability .86) as in RQ6.

Writes results/persuade-el-followup.md and results/persuade-el-followup.csv. Judges with no score file are skipped.
Run (from the study folder):  python scripts/persuade_el_followup.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]
NAMES = {"sonnet": "Sonnet", "haiku": "Haiku", "opus": "Opus", "fable": "Fable", "qwen": "Qwen"}
DRAWS, SEED, REL = 2000, 20261211, 0.857


def scores(run):
    f = RES / "scores" / f"{run}.csv"
    if not f.exists():
        return None
    sc = pd.read_csv(f, dtype={"item_id": str})
    if "ok" in sc:
        sc = sc[sc.ok]
    return sc[sc.repeat == 1].drop_duplicates("item_id").set_index("item_id").Holistic


def sample(name):
    d = pd.read_csv(ROOT / "data" / "samples" / f"{name}.csv", dtype={"text_id_kaggle": str}).set_index("text_id_kaggle")
    d = d[d.ell_status.notna()].copy()
    d["el"] = (d.ell_status.str.strip() == "Yes").astype(float)
    d["hs"] = d.human_score.astype(float)
    return d


def gap(y, d, extra=()):
    X = sm.add_constant(d[["hs", "el", *extra]].astype(float))
    fit = sm.WLS(y - d.hs, X, weights=d.weight).fit(cov_type="HC3")
    return fit.params["el"], fit.bse["el"]


def eiv(y, d, extra=()):
    """Gap corrected for error in the final score (method of moments, as in analysis_rq6.eiv_gap)."""
    w = (d.weight / d.weight.sum()).to_numpy()
    X = np.column_stack([np.ones(len(d)), d.hs, d.el, *[d[c] for c in extra]]).astype(float)
    XtX = (X * w[:, None]).T @ X
    f = d.hs.to_numpy(float)
    XtX[1, 1] -= (1 - REL) * (w * (f - (w * f).sum()) ** 2).sum()
    return np.linalg.solve(XtX, (X * w[:, None]).T @ y.to_numpy(float))[2]


def by_level(y, d):
    out = []
    for s in (2, 3, 4, 5):
        a, b = d[(d.el == 1) & (d.hs == s)], d[(d.el == 0) & (d.hs == s)]
        out.append(f"{(y[a.index] - s).mean():+.2f} vs {np.average(y[b.index] - s, weights=b.weight):+.2f}")
    return out


def main():
    rng = np.random.default_rng(SEED)
    test, train = sample("persuade"), sample("persuade_train")
    rows, L = [], ["# English-learner follow-up (exploratory)", "",
                   "Built by scripts/persuade_el_followup.py (analysis-plan.md, RQ6, added 2026-12-11). Gap = AI minus "
                   "human final score for English learners vs others at the same final score, in points on the 1–6 "
                   "scale (negative = the AI scores English learners lower). ± = 95% interval.", ""]

    # Part 1
    L += ["## Part 1: more essays", "",
          f"Training-half sample: {int(train.el.sum())} English learners, {int((train.el == 0).sum())} others. "
          f"Test half (as in RQ6): {int(test.el.sum())} and {int((test.el == 0).sum())}.", "",
          "| Judge | Test half | Training half | Both halves | Both, corrected for score error |", "|---|---|---|---|---|"]
    lvl = []
    for j in JUDGES:
        a, b = scores(f"persuade-{j}"), scores(f"persuade-train-{j}")
        if b is None:
            continue
        te, tr = test[test.index.isin(a.index)], train[train.index.isin(b.index)]
        both = pd.concat([te.assign(half=0.0), tr.assign(half=1.0)])
        y = pd.concat([a.reindex(te.index), b.reindex(tr.index)])
        g1, s1 = gap(a.reindex(te.index), te)
        g2, s2 = gap(b.reindex(tr.index), tr)
        g3, s3 = gap(y, both, ("half",))
        c3 = eiv(y, both, ("half",))
        rows += [{"part": "more essays", "judge": j, "set": k, "gap": g, "se": s}
                 for k, g, s in [("test", g1, s1), ("train", g2, s2), ("both", g3, s3)]]
        rows.append({"part": "more essays", "judge": j, "set": "both, corrected", "gap": c3})
        L.append(f"| {NAMES[j]} | {g1:+.2f} (± {1.96 * s1:.2f}) | {g2:+.2f} (± {1.96 * s2:.2f}) | "
                 f"{g3:+.2f} (± {1.96 * s3:.2f}) | {c3:+.2f} |")
        lvl.append(f"| {NAMES[j]} | " + " | ".join(by_level(y, both)) + " |")
    n_el = {s: int(((pd.concat([test, train]).el == 1) & (pd.concat([test, train]).hs == s)).sum()) for s in (2, 3, 4, 5)}
    L += ["", "### Both halves: AI minus final score at each level, English learners vs others", "",
          "| Judge | " + " | ".join(f"Score {s} (EL {n_el[s]})" for s in (2, 3, 4, 5)) + " |", "|---|---|---|---|---|", *lvl, ""]

    # Part 2
    fx = ROOT / "data" / "samples" / "persuade_fixed.csv"
    if fx.exists():
        fixed = sample("persuade_fixed")
        chk = pd.read_csv(RES / "persuade-fix-check.csv", dtype={"text_id_kaggle": str}).set_index("text_id_kaggle")
        flagged = set(chk.index[chk.flagged])
        strata = fixed.stratum.to_numpy()
        L += ["## Part 2: fix-the-errors test", "",
              f"{len(fixed)} test-half essays corrected by Sonnet 5.5 ({int(fixed.el.sum())} English learners). "
              f"Flagged corrections: {len(flagged)} (see results/persuade-fix-check.md).", "",
              "| Judge | Gap, originals | Gap, corrected | Change | Share of gap closed | Corrected, flagged left out | "
              "Score lift from correcting: EL / others |", "|---|---|---|---|---|---|---|"]
        for j in JUDGES:
            o, c = scores(f"persuade-{j}"), scores(f"persuade-fixed-{j}")
            if c is None:
                continue
            d = fixed[fixed.index.isin(c.index)]
            yo, yc = o.reindex(d.index), c.reindex(d.index)
            go, gc = gap(yo, d)[0], gap(yc, d)[0]
            st = d.stratum.to_numpy()
            pos = [np.flatnonzero(st == k) for k in np.unique(strata)]
            boot = []
            for _ in range(DRAWS):
                ix = np.concatenate([rng.choice(p, len(p)) for p in pos])
                bd = d.iloc[ix].reset_index(drop=True)
                bo, bc = yo.iloc[ix].reset_index(drop=True), yc.iloc[ix].reset_index(drop=True)
                boot.append((gap(bo, bd)[0], gap(bc, bd)[0]))
            boot = np.array(boot)
            diff = boot[:, 1] - boot[:, 0]
            lo, hi = np.percentile(diff, [2.5, 97.5])
            share = 1 - boot[:, 1] / boot[:, 0]
            slo, shi = np.percentile(share, [2.5, 97.5])
            keep = d[~d.index.isin(flagged)]
            gk = gap(yc.reindex(keep.index), keep)[0]
            lift = yc - yo
            el_l = lift[d.el == 1].mean()
            ot_l = np.average(lift[d.el == 0], weights=d.weight[d.el == 0])
            rows.append({"part": "fix", "judge": j, "gap_original": go, "gap_corrected": gc, "change": gc - go,
                         "change_lo": lo, "change_hi": hi, "share_closed": 1 - gc / go, "share_lo": slo, "share_hi": shi,
                         "gap_corrected_unflagged": gk, "lift_el": el_l, "lift_other": ot_l})
            L.append(f"| {NAMES[j]} | {go:+.2f} | {gc:+.2f} | {gc - go:+.2f} ({lo:+.2f} to {hi:+.2f}) | "
                     f"{100 * (1 - gc / go):.0f}% ({100 * slo:.0f}% to {100 * shi:.0f}%) | {gk:+.2f} | {el_l:+.2f} / {ot_l:+.2f} |")
        L += ["", "Gap on the originals here uses the same 475 essays as RQ6 (unknown status left out), so it matches RQ6.", ""]
    pd.DataFrame(rows).to_csv(RES / "persuade-el-followup.csv", index=False)
    (RES / "persuade-el-followup.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

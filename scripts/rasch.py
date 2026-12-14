"""Step 8: many-facet Rasch model (RQ1 fair scores and RQ2 "where does each AI sit among the graders").

What the model says, in plain words. Each rating depends on three things:
    how good the essay is (essay ability, theta)
    how harsh the grader is (grader harshness, delta)
    how hard the skill is to score well on (skill difficulty, beta)
plus four step points that mark where the 1-2, 2-3, 3-4 and 4-5 boundaries fall (tau, shared by every
grader and skill: a "rating scale" model). Formally, the chance of score k on the 1-5 scale is
proportional to exp(k * (theta - delta - beta) - (tau_1 + ... + tau_k)).

How it's fitted: joint maximum likelihood, the method the standard FACETS program uses (Linacre), coded
here with numpy and scipy so it runs in the project's Python. A weak pull toward 0 on essay ability
(a normal prior with SD 3 logits) keeps essays with all-top or all-bottom scores finite. Harshness,
difficulty and step points are each centred on 0.

Steps:
  1. Human graders only, all 6,330 usable ELLIPSE essays (train + test), all seven scores. Checks the
     plan requires before using the correction: is the grader network connected, do graders fit
     (infit / outfit between 0.5 and 1.5; Linacre's rule of thumb), are the step points in order.
  2. RQ1 fair scores (true score with the graders' harshness taken out). For each test essay and each
     grader slot, essay ability is re-estimated from the OTHER grader's seven ratings only, with the
     model's harshness, difficulty and step points held fixed. The fair score is the expected score an
     average grader would give at that ability. A human is compared with the fair score built from the
     other grader; each AI is compared with the same two fair scores, so both face the same yardstick.
     gap = AI's mean agreement - human's mean agreement, 95% paired bootstrap (2,000 draws, by essay),
     same verdict rules as the classical test. The AI's own harshness is NOT removed (plan rule).
  3. RQ2. Each AI judge is added as a new grader with everything else held at the human model's values
     (anchored), so the humans set the yardstick. Reported for every human and AI grader: harshness
     (logits, and in score points against an average grader), infit and outfit, and harshness on each
     skill. The AIs' fit is measured on essays they didn't help estimate, so it's a slightly stricter
     test than the humans' (noted in the report).

Writes results/rasch-report.md, results/rasch-graders.csv, results/rasch-graders-by-skill.csv,
results/rasch-rq1.csv.
Run (from the study folder):  python scripts/rasch.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_samples import TRAITS, load  # noqa: E402
from analysis_rq1 import DRAWS, SEED, corr_rows, qwk_from_idx, verdict, load_ai  # noqa: E402

RESULTS = ROOT / "results"
K = 5                      # categories 1-5, coded 0-4
CATS = np.arange(K)
PRIOR_SD = 3.0
FIT_LO, FIT_HI = 0.5, 1.5


# ----------------------------------------------------------------------------- model pieces

def probs(lin, tau):
    """Category probabilities for each row of lin (= theta - delta - beta). tau: 4 step points."""
    cum = np.concatenate([[0.0], np.cumsum(tau)])
    eta = np.outer(lin, CATS) - cum
    return np.exp(eta - logsumexp(eta, axis=1, keepdims=True))


def expected(lin, tau):
    p = probs(lin, tau)
    e = p @ CATS
    return e, (p @ CATS ** 2) - e ** 2, p


def fit_mfrm(e, g, s, x, n_e, n_g, n_s):
    """Joint maximum likelihood for essay, grader, skill and step points. Returns a dict of estimates."""
    sizes = [n_e, n_g, n_s, K - 1]
    cuts = np.cumsum(sizes)[:-1]

    def unpack(p):
        th, d, b, t = np.split(p, cuts)
        return th, d - d.mean(), b - b.mean(), t - t.mean()

    def nll(p):
        th, d, b, t = unpack(p)
        lin = th[e] - d[g] - b[s]
        cum = np.concatenate([[0.0], np.cumsum(t)])
        eta = np.outer(lin, CATS) - cum
        logz = logsumexp(eta, axis=1)
        pr = np.exp(eta - logz[:, None])
        ll = eta[np.arange(len(x)), x].sum() - logz.sum() - 0.5 * (th ** 2).sum() / PRIOR_SD ** 2
        resid = x - pr @ CATS
        g_th = np.bincount(e, resid, n_e) - th / PRIOR_SD ** 2
        g_d = -np.bincount(g, resid, n_g)
        g_b = -np.bincount(s, resid, n_s)
        at_or_above = np.cumsum(pr[:, ::-1], axis=1)[:, ::-1][:, 1:]           # P(X >= h), h = 1..4
        reached = (x[:, None] >= np.arange(1, K)).astype(float)
        g_t = (at_or_above - reached).sum(0)
        grad = np.concatenate([g_th, g_d - g_d.mean(), g_b - g_b.mean(), g_t - g_t.mean()])
        return -ll, -grad

    res = minimize(nll, np.zeros(sum(sizes)), jac=True, method="L-BFGS-B",
                   options={"maxiter": 5000, "maxfun": 10000, "gtol": 1e-6})
    th, d, b, t = unpack(res.x)
    return {"theta": th, "delta": d, "beta": b, "tau": t, "converged": res.success, "message": res.message}


def newton_one_facet(groups, n_groups, offset, x, tau, sign, prior_sd=None, iters=100):
    """Estimate one parameter per group with everything else held fixed (anchored).
    lin = offset + sign * param. sign=+1 for essay ability, -1 for harshness."""
    par = np.zeros(n_groups)
    for _ in range(iters):
        e_, v_, _ = expected(offset + sign * par[groups], tau)
        grad = sign * np.bincount(groups, x - e_, n_groups)
        hess = -np.bincount(groups, v_, n_groups)
        if prior_sd:
            grad -= par / prior_sd ** 2
            hess -= 1 / prior_sd ** 2
        step = grad / np.where(hess < 0, hess, -1e-9)
        par -= np.clip(step, -1, 1)
        if np.abs(step).max() < 1e-8:
            break
    return par


def fit_stats(groups, n_groups, x, e_, v_):
    """Infit (information-weighted) and outfit (unweighted mean square) per group."""
    r2 = (x - e_) ** 2
    outfit = np.bincount(groups, r2 / v_, n_groups) / np.bincount(groups, minlength=n_groups)
    infit = np.bincount(groups, r2, n_groups) / np.bincount(groups, v_, n_groups)
    return infit, outfit


def connected(pairs):
    """Is every grader linked to every other through shared essays? pairs: (grader a, grader b)."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b in pairs:
        parent[find(a)] = find(b)
    return len({find(a) for a in list(parent)})


# ----------------------------------------------------------------------------- data

def long_ratings(h):
    """One row per (essay, grader, skill) rating, scores coded 0-4."""
    rows = []
    for slot in (1, 2):
        part = h[["text_id_kaggle", f"Rater_{slot}"] + [f"{t}_{slot}" for t in TRAITS]].copy()
        part.columns = ["essay", "grader"] + TRAITS
        part["slot"] = slot
        rows.append(part.melt(id_vars=["essay", "grader", "slot"], var_name="skill", value_name="score"))
    d = pd.concat(rows).dropna(subset=["score"])
    d["x"] = d.score.astype(int) - 1
    return d


# ----------------------------------------------------------------------------- main

def main():
    humans, _ = load()
    d = long_ratings(humans)
    essays = pd.Index(humans.text_id_kaggle.unique())
    graders = pd.Index(sorted(d.grader.unique(), key=lambda r: int(r.split("_")[1])))
    skills = pd.Index(TRAITS)
    e = essays.get_indexer(d.essay)
    g = graders.get_indexer(d.grader)
    s = skills.get_indexer(d.skill)
    x = d.x.to_numpy()

    # 1. human model
    m = fit_mfrm(e, g, s, x, len(essays), len(graders), len(skills))
    th, de, be, ta = m["theta"], m["delta"], m["beta"], m["tau"]
    print("converged:", m["converged"], m["message"])
    e_, v_, _ = expected(th[e] - de[g] - be[s], ta)
    infit, outfit = fit_stats(g, len(graders), x, e_, v_)
    n_parts = connected(zip(humans.Rater_1, humans.Rater_2))
    info = np.bincount(e, v_, len(essays)) + 1 / PRIOR_SD ** 2
    essay_rel = 1 - np.mean(1 / info) / th.var()

    # harshness in score points: average drop in expected score from an average grader to this grader
    def points(delta_vec, groups, lin0):
        base, _, _ = expected(lin0, ta)
        mine, _, _ = expected(lin0 - delta_vec[groups], ta)
        return pd.Series(base - mine).groupby(groups).mean()

    lin_avg = th[e] - be[s]
    human_pts = points(de, g, lin_avg)
    se_h = 1 / np.sqrt(np.bincount(g, v_, len(graders)))       # standard error of harshness (logits)
    test_ids = set(humans.loc[humans.split == "test", "text_id_kaggle"])
    test_n = pd.concat([humans.loc[humans.split == "test", f"Rater_{k}"] for k in (1, 2)]).value_counts()
    grader_rows = [{"grader": gr, "kind": "human", "ratings": int((g == i).sum()),
                    "test_essays": int(test_n.get(gr, 0)), "harshness_logits": de[i], "se_logits": se_h[i],
                    "harshness_points": human_pts[i], "infit": infit[i], "outfit": outfit[i]}
                   for i, gr in enumerate(graders)]

    # per-skill harshness for humans (anchored: essay ability, skill difficulty and steps held fixed)
    gs = g * len(skills) + s
    hs = newton_one_facet(gs, len(graders) * len(skills), th[e] - be[s], x, ta, sign=-1)
    skill_rows = [{"grader": graders[i // len(skills)], "kind": "human", "skill": skills[i % len(skills)],
                   "harshness_logits": hs[i]} for i in range(len(hs))]

    # 2. RQ1 fair scores, leave one grader out
    test = humans[humans.split == "test"].set_index("text_id_kaggle")
    dt = d[d.essay.isin(test.index)]
    t_ess = pd.Index(test.index)
    fair = {}
    essay_out = pd.DataFrame({"theta": th}, index=essays)
    for slot in (1, 2):
        other = d[d.slot != slot]                                   # all essays; test subset used below
        ge = essays.get_indexer(other.essay)
        off = -de[graders.get_indexer(other.grader)] - be[skills.get_indexer(other.skill)]
        th_loo = newton_one_facet(ge, len(essays), off, other.x.to_numpy(), ta, sign=+1, prior_sd=PRIOR_SD)
        essay_out[f"theta_without_grader_{slot}"] = th_loo
        th_loo = pd.Series(th_loo, index=essays).loc[t_ess].to_numpy()
        fair[slot] = pd.DataFrame({t: expected(th_loo - be[j], ta)[0] + 1 for j, t in enumerate(TRAITS)},
                                  index=t_ess)
    essay_out.index.name = "text_id_kaggle"
    essay_out.to_csv(RESULTS / "rasch-essays.csv")

    ai, incl = load_ai()
    rng = np.random.default_rng(SEED)
    rq1 = []
    for t in TRAITS:
        ok = test[f"{t}_1"].notna() & test[f"{t}_2"].notna()
        ids = test.index[ok]
        g1, g2 = test.loc[ids, f"{t}_1"].to_numpy(int), test.loc[ids, f"{t}_2"].to_numpy(int)
        f1, f2 = fair[1].loc[ids, t].to_numpy(), fair[2].loc[ids, t].to_numpy()   # f1 built without grader 1
        idx = rng.integers(0, len(ids), size=(DRAWS, len(ids)))

        def whole(v):
            return np.clip(np.rint(v), 1, 5).astype(int) - 1

        def agree(a, b_, ix=None):
            if ix is not None:
                a, b_ = a[ix], b_[ix]
            return {"r": corr_rows(a, b_), "qwk": qwk_from_idx(whole(a), whole(b_))}

        human = {k: (agree(g1, f1)[k] + agree(g2, f2)[k]) / 2 for k in ("r", "qwk")}
        human_b = {k: (agree(g1, f1, idx)[k] + agree(g2, f2, idx)[k]) / 2 for k in ("r", "qwk")}
        for judge, sc in ai.items():
            common = ids.isin(sc.index)
            if not common.all():
                raise ValueError(f"{judge} is missing test essays")
            a = sc.loc[ids, t].to_numpy(float)
            aim = {k: (agree(a, f1)[k] + agree(a, f2)[k]) / 2 for k in ("r", "qwk")}
            aim_b = {k: (agree(a, f1, idx)[k] + agree(a, f2, idx)[k]) / 2 for k in ("r", "qwk")}
            row = {"trait": t, "judge": judge, "essays": len(ids)}
            for k in ("r", "qwk"):
                gap_b = aim_b[k] - human_b[k]
                lo, hi = np.percentile(gap_b, [2.5, 97.5])
                row.update({f"{k}_ai": aim[k][0], f"{k}_human": human[k][0], f"{k}_gap": aim[k][0] - human[k][0],
                            f"{k}_lo": lo, f"{k}_hi": hi, f"{k}_verdict": verdict(lo, hi)})
            rq1.append(row)
    rq1 = pd.DataFrame(rq1)

    # 3. RQ2: each AI as an anchored new grader
    th_s = pd.Series(th, index=essays)
    for judge, sc in ai.items():
        long = sc.reset_index().melt(id_vars="item_id", var_name="skill", value_name="score")
        long = long[long.item_id.isin(essays)]
        lin0 = th_s.loc[long.item_id].to_numpy() - be[skills.get_indexer(long.skill)]
        xa = long.score.to_numpy(int) - 1
        zero = np.zeros(len(xa), dtype=int)
        dj = newton_one_facet(zero, 1, lin0, xa, ta, sign=-1)[0]
        ea, va, _ = expected(lin0 - dj, ta)
        inf_a, out_a = fit_stats(zero, 1, xa, ea, va)
        pts = points(np.array([dj]), zero, lin0)[0]
        grader_rows.append({"grader": judge, "kind": "AI", "ratings": len(xa),
                            "test_essays": int(long.item_id.isin(test_ids).sum() / len(skills)),
                            "harshness_logits": dj, "se_logits": 1 / np.sqrt(va.sum()),
                            "harshness_points": pts, "infit": inf_a[0], "outfit": out_a[0]})
        sk = skills.get_indexer(long.skill)
        hs_a = newton_one_facet(sk, len(skills), lin0, xa, ta, sign=-1)
        skill_rows += [{"grader": judge, "kind": "AI", "skill": skills[i], "harshness_logits": hs_a[i]}
                       for i in range(len(skills))]
    gr = pd.DataFrame(grader_rows)
    gs_df = pd.DataFrame(skill_rows)
    gr.to_csv(RESULTS / "rasch-graders.csv", index=False)
    gs_df.to_csv(RESULTS / "rasch-graders-by-skill.csv", index=False)
    rq1.to_csv(RESULTS / "rasch-rq1.csv", index=False)

    # ------------------------------------------------------------------ report
    hum = gr[gr.kind == "human"]
    misfit = hum[(hum.infit < FIT_LO) | (hum.infit > FIT_HI) | (hum.outfit < FIT_LO) | (hum.outfit > FIT_HI)]
    L = ["# Many-facet Rasch results (RQ1 fair scores, RQ2 graders)", "",
         "Built by scripts/rasch.py. Rating scale model: essay ability, grader harshness, skill difficulty, "
         "shared step points. Joint maximum likelihood (the FACETS method), human graders only, all "
         f"{len(essays):,} usable essays and {len(x):,} ratings. AI judges are added afterwards as anchored "
         "graders, so the humans set the yardstick.", "",
         "## Checks before using the correction (plan section 6, RQ1)", "",
         f"- Model converged: {'yes' if m['converged'] else 'no'}.",
         f"- Grader network: {n_parts} connected part{'s' if n_parts > 1 else ''} "
         f"({'every grader is linked to every other through shared essays' if n_parts == 1 else 'NOT fully linked'}).",
         f"- Grader fit: {len(hum) - len(misfit)} of {len(hum)} human graders have infit and outfit between "
         f"{FIT_LO} and {FIT_HI}" + (f"; outside: {', '.join(misfit.grader)}." if len(misfit) else "."),
         f"- Step points (1-2, 2-3, 3-4, 4-5 boundaries, logits): "
         f"{', '.join(f'{v:+.2f}' for v in ta)} ({'in order' if np.all(np.diff(ta) > 0) else 'NOT in order'}).",
         f"- Skill difficulty (logits, higher = harder to score well on): "
         + ", ".join(f"{sk} {v:+.2f}" for sk, v in zip(TRAITS, be)) + ".",
         f"- Essay ability reliability (separation): {essay_rel:.2f}.", ""]

    L += ["## RQ1 with Rasch fair scores", "",
          "Yardstick: each test essay's fair score (the score an average grader would give), built from one "
          "grader's seven ratings with that grader's harshness taken out. A human is scored against the fair "
          "score built from the other grader; each AI is scored against the same two fair scores. Gap = AI "
          "minus human. The AI's own harshness is not removed.", ""]
    for k, name in (("r", "Correlation"), ("qwk", "QWK")):
        ov = rq1[rq1.trait == "Overall"]
        L += [f"### Overall score: {name}", "",
              "| Judge | AI with fair score | Human with fair score | Gap | 95% interval | Verdict |",
              "|---|---|---|---|---|---|"]
        for r in ov.itertuples():
            L.append(f"| {r.judge} | {getattr(r, f'{k}_ai'):.3f} | {getattr(r, f'{k}_human'):.3f} | "
                     f"{getattr(r, f'{k}_gap'):+.3f} | {getattr(r, f'{k}_lo'):+.3f} to {getattr(r, f'{k}_hi'):+.3f} | "
                     f"{getattr(r, f'{k}_verdict')} |")
        L.append("")
        L += [f"### All seven scores: {name} gap (verdict)", "",
              "| Judge | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
        for j in rq1.judge.unique():
            sub = rq1[rq1.judge == j].set_index("trait")
            L.append(f"| {j} | " + " | ".join(f"{sub.loc[t, f'{k}_gap']:+.2f} ({sub.loc[t, f'{k}_verdict']})"
                                              for t in TRAITS) + " |")
        L.append("")

    L += ["## RQ2: every grader on one scale", "",
          "Harshness: positive = harsher than the average human grader. Points = how much lower this grader's "
          "scores run than an average grader's on the same essays (1-5 scale). Infit/outfit near 1 = ratings "
          "as consistent as the model expects; below 0.5 = too predictable (e.g. always the same score); "
          "above 1.5 = erratic. The AIs are measured on essays they didn't help estimate, a slightly stricter "
          "test than the humans get.", "",
          "| Grader | Kind | Ratings | Test essays | Harshness (logits, ±SE) | Harshness (points) | Rank by harshness (1 = harshest) | Infit | Outfit |",
          "|---|---|---|---|---|---|---|---|---|"]
    gr["rank"] = gr.harshness_logits.rank(ascending=False).astype(int)
    for r in gr.sort_values("harshness_logits", ascending=False).itertuples():
        L.append(f"| {r.grader} | {r.kind} | {r.ratings:,} | {r.test_essays:,} | {r.harshness_logits:+.2f} ± {r.se_logits:.2f} | {r.harshness_points:+.2f} | "
                 f"{r.rank} of {len(gr)} | {r.infit:.2f} | {r.outfit:.2f} |")
    med = hum[["harshness_logits", "harshness_points", "infit", "outfit"]].median()
    L += ["", f"Median human: harshness {med.harshness_logits:+.2f} logits ({med.harshness_points:+.2f} points), "
          f"infit {med.infit:.2f}, outfit {med.outfit:.2f}. Human harshness ranges from "
          f"{hum.harshness_points.min():+.2f} to {hum.harshness_points.max():+.2f} points.", ""]

    piv = gs_df.pivot(index="grader", columns="skill", values="harshness_logits")[TRAITS]
    hmed = piv.loc[hum.grader].median()
    hmax = piv.loc[hum.grader].max()
    L += ["## RQ2: harshness on each skill (logits)", "",
          "Positive = harsher on that skill than the average grader is overall. Each grader's harshness is "
          "estimated separately for each skill, with essay ability and skill difficulty held fixed.", "",
          "| Grader | " + " | ".join(TRAITS) + " |", "|---|" + "---|" * len(TRAITS),
          "| median human | " + " | ".join(f"{v:+.2f}" for v in hmed) + " |",
          "| harshest human | " + " | ".join(f"{v:+.2f}" for v in hmax) + " |"]
    for j in ai:
        L.append(f"| {j} | " + " | ".join(f"{v:+.2f}" for v in piv.loc[j]) + " |")
    # halo check: how much each judge's six skill scores move together (test essays)
    six = TRAITS[1:]

    def mean_inter_r(frame):
        c = frame[six].astype(float).corr().to_numpy()
        return c[np.triu_indices(len(six), 1)].mean()
    halo = {"single grader (mean of grader 1 and 2)": np.mean(
        [mean_inter_r(test[[f"{t}_{k}" for t in six]].set_axis(six, axis=1)) for k in (1, 2)])}
    halo.update({j: mean_inter_r(sc.loc[sc.index.isin(test.index)]) for j, sc in ai.items()})
    L += ["", "## Caveat for the per-skill fair-score results: how much each judge's skills move together", "",
          "The Rasch yardstick has one ability per essay, so its six skill fair scores all rank essays the "
          "same way. A judge whose skill scores move together (a halo) lines up with that yardstick more "
          "easily than one who scores each skill on its own merits. Read the per-skill fair-score results "
          "with this in mind; the classical per-skill results (rq1-report.md) don't have this issue.", "",
          "| Judge | Mean correlation among the six skill scores |", "|---|---|"]
    L += [f"| {j} | {v:.2f} |" for j, v in halo.items()]
    (RESULTS / "rasch-report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

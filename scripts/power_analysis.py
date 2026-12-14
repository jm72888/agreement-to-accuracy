"""
Power analysis (plan section 6c), run before any test-essay AI results are analyzed.

What it uses, in plain English:
  - Human scores from ELLIPSE (score distribution, how well two graders agree, group sizes).
  - AI behaviour from TRAINING-essay runs only (the tuning runs): how harsh, how spread out, how
    noisy. No test-essay AI scores are read.

What it answers:
  RQ1  With 2,518 essays, how small a difference in accuracy between the AI and a human grader can
       we detect? (Simulation: "who better predicts grader 2: the AI or grader 1?", paired bootstrap.)
  RQ2  With N essays, how precisely is a grader's harshness known? (Supports the 50-essay rule.)
  RQ3  With 200 (and 50) edited essays, how small a score drop can we detect, after the Holm
       correction? Can the equivalence test confirm that a control edit changed nothing?
  RQ6  With the real group sizes, how small a difference in the AI's error between student groups
       can we detect?

Everything is at 80% power, two-sided alpha .05 unless stated. Results -> results/power-analysis.md.
Run (from the study folder):  python scripts/power_analysis.py
"""

import numpy as np
import pandas as pd
from scipy import stats

import scoring as S
from prepare_samples import load

RNG = np.random.default_rng(20261210)
OUT = S.RESULTS / "power-analysis.md"


def cut(x, thresholds):
    """Turn a continuous score into whole-number scores 1-5 at the given thresholds."""
    return 1 + np.searchsorted(thresholds, x)


def thresholds_for(props):
    """Normal-curve cut points that reproduce a score distribution (proportions of 1..5)."""
    return stats.norm.ppf(np.cumsum(props)[:-1])


# ---------------------------------------------------------------- RQ1
def rq1(h, ai_props, n_sims=200, n_boot=400):
    """Minimal detectable difference in correlation-with-grader-2 between AI and grader 1.
    The simulated AI uses the score distribution Sonnet gave the training essays (harsh and bunched),
    and its error ranges from much larger to much smaller than a human's. Detection is two-sided:
    the bootstrap interval excludes 0 in either direction."""
    props = h.Overall_1.value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0).to_numpy()
    r_hh = h.Overall_1.corr(h.Overall_2)
    n = len(h)
    # A human = true score + error, scaled so two humans correlate as they do in the real data.
    # On the 1-5 scale, cutting loses some correlation, so the latent error is found by search.
    def human_corr(sig):
        T = RNG.standard_normal(200_000)
        a = cut((T + sig * RNG.standard_normal(T.size)) / np.sqrt(1 + sig**2), thresholds_for(props))
        b = cut((T + sig * RNG.standard_normal(T.size)) / np.sqrt(1 + sig**2), thresholds_for(props))
        return np.corrcoef(a, b)[0, 1]
    sig_h = min(np.linspace(0.5, 1.6, 45), key=lambda s: abs(human_corr(s) - r_hh))
    th_h, th_ai = thresholds_for(props), thresholds_for(ai_props)

    def simulate(sig_ai):
        T = RNG.standard_normal(n)
        h1 = cut((T + sig_h * RNG.standard_normal(n)) / np.sqrt(1 + sig_h**2), th_h)
        h2 = cut((T + sig_h * RNG.standard_normal(n)) / np.sqrt(1 + sig_h**2), th_h)
        ai = cut((T + sig_ai * RNG.standard_normal(n)) / np.sqrt(1 + sig_ai**2), th_ai)
        return h1, h2, ai

    def boot_ci(h1, h2, ai):
        idx = RNG.integers(0, n, (n_boot, n))
        def rows_corr(x, y):
            x, y = x[idx], y[idx]
            xm, ym = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
            return (xm * ym).sum(1) / np.sqrt((xm**2).sum(1) * (ym**2).sum(1))
        diff = rows_corr(ai, h2) - rows_corr(h1, h2)
        return np.percentile(diff, [2.5, 97.5])

    out = []
    for sig_ai in np.geomspace(sig_h * 1.6, sig_h * 0.15, 14):   # smaller AI error = more accurate AI
        hits, deltas = 0, []
        for _ in range(n_sims):
            h1, h2, ai = simulate(sig_ai)
            deltas.append(np.corrcoef(ai, h2)[0, 1] - np.corrcoef(h1, h2)[0, 1])
            lo, hi = boot_ci(h1, h2, ai)
            hits += (lo > 0) or (hi < 0)
        out.append((np.mean(deltas), hits / n_sims))
    return r_hh, out


# ---------------------------------------------------------------- RQ2
def rq2(d):
    """How precisely a grader's harshness is known from N essays: SE of their mean gap to the co-grader."""
    long = pd.concat([
        d[["Overall_1", "Overall_2"]].rename(columns={"Overall_1": "me", "Overall_2": "other"}),
        d[["Overall_2", "Overall_1"]].rename(columns={"Overall_2": "me", "Overall_1": "other"})]).dropna()
    sd_gap = (long.me - long.other).std()
    return sd_gap, {n: 1.96 * sd_gap / np.sqrt(n) for n in (10, 25, 50, 100, 200, 400)}


# ---------------------------------------------------------------- RQ3
def rq3_noise():
    """SD of the change in a score when the same TRAINING essay is scored twice (tuning runs:
    Sonnet main-v1 at low vs high effort, which barely differ). Used as the noise in a score change."""
    a = pd.read_csv(S.RESULTS / "scores" / "tune-sonnet-v1-low.csv", dtype={"item_id": str}).set_index("item_id")
    b = pd.read_csv(S.RESULTS / "scores" / "tune-sonnet-v1-high.csv", dtype={"item_id": str}).set_index("item_id")
    return np.mean([(a[x] - b.loc[a.index, x]).std() for x in S.DIMENSIONS])


def mde_one_sample(sd, n, alpha, power=0.8):
    """Smallest true mean change a one-sample t test detects."""
    df = n - 1
    return (stats.t.ppf(1 - alpha / 2, df) + stats.t.ppf(power, df)) * sd / np.sqrt(n)


def tost_power(sd, n, margin, alpha=0.05):
    """Chance the equivalence test confirms 'no change' when the true change is 0."""
    se = sd / np.sqrt(n)
    t_crit = stats.t.ppf(1 - alpha, n - 1)
    return max(0.0, 2 * stats.t.cdf(margin / se - t_crit, n - 1) - 1)


# ---------------------------------------------------------------- RQ6
def rq6(t, err_sd, n_tests):
    """Smallest gap in mean AI error between a group and the rest of the test essays, Holm worst case."""
    alpha = 0.05 / n_tests
    rows = []
    for col in ["gender", "race_ethnicity", "grade", "SES"]:
        for g, n_g in t[col].value_counts().items():
            if n_g < 100:
                continue
            n_r = len(t) - n_g
            se = err_sd * np.sqrt(1 / n_g + 1 / n_r)
            rows.append((col, g, n_g, (stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(0.8)) * se))
    return rows


def main():
    d, _ = load()
    t = d[d.split == "test"]
    tune = pd.read_csv(S.RESULTS / "scores" / "tune-sonnet-v1-low.csv", dtype={"item_id": str}).set_index("item_id")
    ai_props = tune.Overall.value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0).to_numpy()
    train_h = d.set_index("text_id_kaggle").loc[tune.index]
    err_sd = (tune.Overall - train_h.Overall).std()

    hum_props = t.Overall_1.value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0).to_numpy()
    r_hh, curve_ai = rq1(t, ai_props)
    _, curve_hum = rq1(t, hum_props)
    sd_gap, se_by_n = rq2(t)
    noise = rq3_noise()
    groups = rq6(t, err_sd, n_tests=12)

    def crossings(curve):
        """Where power first reaches 80% on each side of 'no difference' (linear interpolation)."""
        out = {}
        z = min(range(len(curve)), key=lambda i: curve[i][1])
        for side, rng in (("worse", range(z, 0, -1)), ("better", range(z, len(curve) - 1))):
            for i in rng:
                j = i - 1 if side == "worse" else i + 1
                (d0, p0), (d1, p1) = curve[i], curve[j]
                if p0 < 0.8 <= p1:
                    out[side] = d0 + (0.8 - p0) * (d1 - d0) / (p1 - p0)
                    break
        return out
    lines = ["# Power analysis (plan section 6c)", "",
             "Run before any test-essay AI results were analyzed. Human data from ELLIPSE; AI behaviour from the",
             "training-essay tuning runs only. Built by scripts/power_analysis.py (seed 20261210).", "",
             "## RQ1: AI vs a human grader (2,518 test essays)", "",
             f"Two human graders correlate r = {r_hh:.2f} on Overall in the test half. Simulated: does the AI or",
             "grader 1 better predict grader 2? 95% paired bootstrap interval; 'detected' if it excludes 0.",
             "Two cases: the AI spreads its scores like Sonnet did on training essays (mostly 2s, no 4s or 5s),",
             "or like a human grader.", ""]
    for label, curve in (("Sonnet-like score spread", curve_ai), ("Human-like score spread", curve_hum)):
        cr = crossings(curve)
        lines += [f"**{label}**", "", "| True difference in correlation (AI minus human) | Power |", "|---|---|"]
        lines += [f"| {dl:+.3f} | {pw:.0%} |" for dl, pw in curve]
        found = "; ".join(f"AI {k}: {v:+.3f}" for k, v in cr.items()) or "not reached"
        lines += ["", f"80% power reached at: {found}.", ""]
    lines += ["**Reading:** with 2,518 essays, differences of about 0.04–0.05 in correlation are detected either way.",
              "The ±0.05 'as good as' margin is about the same size, so equivalence can be shown only when the true",
              "difference is near 0. With Sonnet-like bunching the AI cannot even match a human in correlation,",
              "however small its error: using only 2s and 3s caps the correlation. Scale use matters.", "",
              "## RQ2: how precisely a grader's harshness is known", "",
              f"SD of the gap between a grader and their co-grader (Overall): {sd_gap:.2f} points.", "",
              "| Essays graded | Harshness known to within (95%) |", "|---|---|"]
    lines += [f"| {n} | ±{v:.2f} points |" for n, v in se_by_n.items()]
    lines += ["", "With 50 essays a grader's harshness is known to about ±0.2 points; below that the interval",
              "is too wide to place them individually. Supports the 50-essay rule.", "",
              "## RQ3: stress test", "",
              f"Noise in a score change (same training essay scored twice, Sonnet): SD {noise:.2f} points. Real",
              "edits also vary in effect from essay to essay, so the table also assumes SD 0.50 and 0.70.", "",
              "| SD of change | Essays | Smallest detectable mean drop (12 tests, Holm worst case) | Equivalence test confirms a ±0.2 control |",
              "|---|---|---|---|"]
    for sd in (round(noise, 2), 0.5, 0.7):
        for n in (200, 50):
            lines.append(f"| {sd:.2f} | {n} | {mde_one_sample(sd, n, 0.05 / 12):.2f} points | {tost_power(sd, n, 0.2):.0%} |")
    lines += ["", "## RQ6: fairness (groups of 100+ test essays, 12 comparisons, Holm worst case)", "",
              f"SD of AI error (AI minus final score, Sonnet, training essays): {err_sd:.2f} points.", "",
              "| Group | Essays | Smallest detectable gap in mean error vs the rest |", "|---|---|---|"]
    lines += [f"| {col}: {g} | {n} | {m:.2f} points |" for col, g, n, m in groups]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

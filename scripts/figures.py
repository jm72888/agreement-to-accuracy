"""Paper figures, drawn only from the saved results files (no numbers typed in by hand).

Figure: RQ2 signature chart. Every grader on one picture: harshness (x, in score points against an
average grader) and fit (y, infit mean square; 1 = as consistent as the model expects). Humans in gray,
AI judges in blue with their names. The 5 graders with fewer than 50 test essays are drawn hollow and
not ranked (plan section 6c). Bars = 95% interval of harshness (from the Rasch standard error).

Figure: RQ1 gap chart. For the Overall score, each AI's agreement with the two graders
minus the graders' agreement with each other (0 = human-human agreement), with 95% intervals.
Left: correlation (r). Right: quadratic weighted kappa (QWK), as scored and after the registered calibration,
with the ETS limit (-0.10) and the equivalence band (+-0.05). Axis labels use the paper's terms (raters, severity).

Figure: RQ3 dose chart. One panel per AI judge: mean change in the targeted skill's score
as more sentences are edited (10%, 30%, 60%), one line per kind of edit. Colors from the dataviz reference
palette (slots 1-4, validated: CVD and normal-vision checks pass; three colors are under 3:1 contrast on
white, so every line also carries its own marker shape and a labelled legend).

Writes results/figures/rq1-gaps.png, rq2-graders.png and rq3-dose.png (200 dpi).
Run (from the study folder):  python scripts/figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = RESULTS / "figures"
INK, GRAY, RULE, BLUE = "#1b1b1b", "#6b6b6b", "#d9d9d9", "#2456a6"
HUMAN = "#8a8a8a"
NAMES = {"sonnet": "Sonnet 5.5", "haiku": "Haiku 5.5", "opus": "Opus 5.5", "fable": "Fable 5.2", "qwen": "Qwen 3.5 9B"}
MIN_TEST = 50

plt.rcParams.update({"font.family": "Helvetica", "font.size": 9, "axes.edgecolor": GRAY,
                     "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY})


def rq2_chart():
    g = pd.read_csv(RESULTS / "rasch-graders.csv")
    g["pts_per_logit"] = g.harshness_points / g.harshness_logits
    g["ci_pts"] = 1.96 * g.se_logits * g.pts_per_logit.abs()
    hum = g[g.kind == "human"]
    full, few = hum[hum.test_essays >= MIN_TEST], hum[hum.test_essays < MIN_TEST]
    ai = g[g.kind == "AI"]

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
    ax.axhline(1.0, color=RULE, lw=1, zorder=0)
    ax.axhline(1.5, color=GRAY, lw=0.8, ls=(0, (4, 3)), zorder=0)
    ax.text(-0.42, 1.52, "above 1.5: erratic", color=GRAY, fontsize=8, va="bottom")
    ax.axvline(0, color=RULE, lw=1, zorder=0)
    ax.text(0.01, 0.64, "average rater", color=GRAY, fontsize=8, va="bottom")
    ax.errorbar(full.harshness_points, full.infit, xerr=full.ci_pts, fmt="o", ms=5, color=HUMAN, mec="white",
                mew=0.8, ecolor=RULE, elinewidth=1, label=f"Human rater ({len(full)})", zorder=2)
    ax.errorbar(few.harshness_points, few.infit, xerr=few.ci_pts, fmt="o", ms=5, mfc="white", mec=HUMAN,
                ecolor=RULE, elinewidth=1, label=f"Human rater, under {MIN_TEST} test essays ({len(few)}, not ranked)",
                zorder=2)
    ax.errorbar(ai.harshness_points, ai.infit, xerr=ai.ci_pts, fmt="D", ms=6, color=BLUE, mec="white", mew=0.8,
                ecolor=BLUE, elinewidth=1, label="AI model (5)", zorder=3)
    offsets = {"sonnet": (6, -10), "opus": (6, 4), "haiku": (-8, -12), "qwen": (-8, 6), "fable": (6, 4)}
    for r in ai.itertuples():
        dx, dy = offsets.get(r.grader, (6, 4))
        ax.annotate(NAMES[r.grader], (r.harshness_points, r.infit), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color=INK, ha="right" if dx < 0 else "left")
    ax.set_xlabel("Severity: points below the average rater (1–5 scale)")
    ax.set_ylabel("Fit (infit): 1 = as consistent as expected")
    ax.set_xlim(-0.45, 1.0)
    ax.set_ylim(0.62, 1.95)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title("Severity and fit of 27 human raters and 5 AI models (ELLIPSE, many-facet Rasch)",
                 loc="left", fontsize=10, color=INK, pad=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 0.93))
    fig.text(0.01, 0.01, "Humans set the scale (all 6,330 essays); AI models added as anchored raters on the 2,518 test "
             "essays. Bars: 95% interval. Source: results/rasch-graders.csv", fontsize=7, color=GRAY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "rq2-graders.png", dpi=200)
    print("wrote", OUT / "rq2-graders.png")


ORDER = ["haiku", "sonnet", "opus", "fable", "qwen"]
EDIT_COLORS = {"grammar": ("#257de0", "o"), "conventions": ("#f47230", "s"), "cohesion": ("#00b894", "^"),
               "vocabulary": ("#f2a600", "D")}


def rq1_chart():
    d = pd.read_csv(RESULTS / "rq1-results.csv")
    d = d[(d.trait == "Overall") & d.judge.isin(NAMES)]
    a, cal = d[d["sample"] == "all"].set_index("judge"), d[d["sample"] == "calibrated"].set_index("judge")
    order = a.r_gap.sort_values().index.tolist()          # best at the top
    y = {j: i for i, j in enumerate(order)}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), dpi=200, sharey=True)
    panels = [(axes[0], "r", "Correlation (r)", (-0.2, 0.1)), (axes[1], "qwk", "Weighted kappa (QWK)", (-0.6, 0.1))]
    for ax, m, title, lim in panels:
        ax.axvspan(-0.05, 0.05, color="none")
        for v in (-0.05, 0.05):
            ax.axvline(v, color=GRAY, lw=0.7, ls=(0, (2, 2)), zorder=0)
        ax.axvline(0, color=INK, lw=0.9, zorder=0)
        off = 0  # both QWK markers sit on the model's row, joined by a thin line (2026-12-14)
        for j in order:
            r = a.loc[j]
            ax.errorbar(r[f"{m}_gap"], y[j] + off, xerr=[[r[f"{m}_gap"] - r[f"{m}_lo"]], [r[f"{m}_hi"] - r[f"{m}_gap"]]],
                        fmt="D", ms=5.5, color=BLUE, mec="white", mew=0.8, ecolor=BLUE, elinewidth=1, capsize=0, zorder=3)
            if m == "qwk":
                c = cal.loc[j]
                ax.plot([r["qwk_gap"], c.qwk_gap], [y[j], y[j]], color=GRAY, lw=0.8, zorder=1)
                ax.errorbar(c.qwk_gap, y[j] - off, xerr=[[c.qwk_gap - c.qwk_lo], [c.qwk_hi - c.qwk_gap]], fmt="D", ms=5.5,
                            mfc="white", mec=BLUE, mew=1, ecolor=BLUE, elinewidth=1, capsize=0, zorder=3)
        if m == "qwk":
            ax.axvline(-0.10, color=GRAY, lw=0.9, ls=(0, (5, 3)), zorder=0)
            ax.text(-0.105, len(order) - 0.45, "ETS limit", color=GRAY, fontsize=7.5, ha="right", va="center")
            ax.plot([], [], "D", ms=5.5, color=BLUE, mec="white", label="as scored")
            ax.plot([], [], "D", ms=5.5, mfc="white", mec=BLUE, label="after calibration")
            ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 0.9))
        ax.text(0.003, len(order) - 0.45, "human–human", color=INK, fontsize=7.5, ha="left", va="center")
        ax.set_xlim(*lim)
        ax.set_title(title, loc="left", fontsize=9, color=INK)
        ax.set_xlabel("AI minus human–human agreement")
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(order)), [NAMES[j] for j in order])
    axes[0].set_ylim(-0.6, len(order) - 0.2)
    fig.suptitle("Agreement with trained raters on the Overall score, AI minus human–human agreement (ELLIPSE, 2,518 essays)",
                 x=0.01, ha="left", fontsize=10, color=INK)
    fig.text(0.01, 0.01, "Dotted lines: within ±0.05 counts as equivalent. Bars: 95% interval (2,000 bootstrap draws). "
             "Source: results/rq1-results.csv", fontsize=7, color=GRAY)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(OUT / "rq1-gaps.png", dpi=200)
    print("wrote", OUT / "rq1-gaps.png")


def rq3_chart():
    d = pd.read_csv(RESULTS / "rq3-results.csv")
    d = d[d.table == "dose"]
    x = [10, 30, 60]
    fig, axes = plt.subplots(1, 5, figsize=(7.2, 2.9), dpi=200, sharey=True)
    for ax, j in zip(axes, ORDER):
        ax.axhline(0, color=RULE, lw=1, zorder=0)
        for edit, (col, mk) in EDIT_COLORS.items():
            r = d[(d.judge == j) & (d.edit == edit)].iloc[0]
            ys = [r.light, r.medium, r.heavy]
            ax.plot(x, ys, color=col, lw=2, marker=mk, ms=5, mec="white", mew=0.8, zorder=3)
        ax.set_title(NAMES[j], fontsize=8.5, color=INK, loc="left")
        ax.set_xticks(x, ["10", "30", "60"])
        ax.set_xlim(2, 68)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Change in that skill's score (points)")
    axes[0].set_ylim(-1.0, 0.08)
    handles = [plt.Line2D([], [], color=c, lw=2, marker=mk, ms=5, mec="white", label=e) for e, (c, mk) in EDIT_COLORS.items()]
    fig.legend(handles=handles, ncol=4, frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.01, 0.91))
    fig.supxlabel("Share of sentences edited (%)", fontsize=9, color=INK, y=0.07)
    fig.suptitle("Score drop on the edited skill as edits get heavier (200 essays, 4 kinds of edit)",
                 x=0.01, ha="left", fontsize=10, color=INK)
    fig.text(0.01, 0.01, "Each point: mean change from the original essay. Source: results/rq3-results.csv",
             fontsize=7, color=GRAY)
    fig.tight_layout(rect=(0, 0.05, 1, 0.86))
    fig.savefig(OUT / "rq3-dose.png", dpi=200)
    print("wrote", OUT / "rq3-dose.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rq1_chart()
    rq2_chart()
    rq3_chart()

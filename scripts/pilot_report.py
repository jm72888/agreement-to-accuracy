"""
Step 5d: first look at the pilot (50 training essays). A pipeline check, not a result.

What it reports for each AI judge, in plain English:
  - how many essays came back with usable scores, and the cost per essay
  - average score and spread, next to the human graders' (is the AI harsher? does it bunch up?)
  - correlation with the two-grader average (the final score)
  - agreement with a single human grader (exact match and QWK), next to how well the two human
    graders agree with each other on the same essays

Fifty essays are too few for conclusions; the real analysis is step 8, on test essays only.

Run (from the study folder):  python scripts/pilot_report.py
"""

import json

import numpy as np
import pandas as pd

import scoring as S
from prepare_samples import load

JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]


def qwk(a, b):
    """Quadratic weighted kappa for two sets of 1-5 scores."""
    a, b = np.asarray(a, int) - 1, np.asarray(b, int) - 1
    obs = np.zeros((5, 5))
    for i, j in zip(a, b):
        obs[i, j] += 1
    w = np.array([[(i - j) ** 2 for j in range(5)] for i in range(5)]) / 16
    exp = np.outer(obs.sum(1), obs.sum(0)) / obs.sum()
    return 1 - (w * obs).sum() / (w * exp).sum()


def main():
    humans, _ = load()
    humans = humans.set_index("text_id_kaggle")
    ids = pd.read_csv(S.DATA / "samples" / "pilot.csv", dtype={"text_id_kaggle": str}).text_id_kaggle
    h = humans.loc[ids]
    ledger = json.loads((S.RESULTS / "batches.json").read_text())

    rows, dim_rows = [], []
    for judge in JUDGES:
        f = S.RESULTS / "scores" / f"pilot-{judge}.csv"
        if not f.exists():
            continue
        ai = pd.read_csv(f, dtype={"item_id": str}).dropna(subset=["Overall"]).set_index("item_id")
        ai = ai[ai.index.isin(ids)]
        cost = ledger.get(f"pilot-{judge}", {}).get("actual_cost")
        per_dim = {}
        for d in S.DIMENSIONS:
            both = h[[f"{d}_1", f"{d}_2", d]].join(ai[d].rename("ai"), how="inner").dropna()
            hh_exact = (both[f"{d}_1"] == both[f"{d}_2"]).mean()
            ai_exact = ((both.ai == both[f"{d}_1"]).mean() + (both.ai == both[f"{d}_2"]).mean()) / 2
            per_dim[d] = {
                "n": len(both), "ai_mean": both.ai.mean(), "human_mean": both[d].mean(),
                "ai_sd": both.ai.std(), "human_sd": pd.concat([both[f"{d}_1"], both[f"{d}_2"]]).std(),
                "r_final": both.ai.corr(both[d]),
                "ai_exact": ai_exact, "hh_exact": hh_exact,
                "ai_qwk": (qwk(both.ai, both[f"{d}_1"]) + qwk(both.ai, both[f"{d}_2"])) / 2,
                "hh_qwk": qwk(both[f"{d}_1"], both[f"{d}_2"]),
            }
            dim_rows.append({"judge": judge, "dimension": d, **per_dim[d]})
        o = per_dim["Overall"]
        rows.append({"judge": judge, "scored": len(ai), "cost_per_essay": (cost / len(ai)) if cost else 0.0,
                     **{k: o[k] for k in ("ai_mean", "human_mean", "ai_sd", "human_sd", "r_final",
                                          "ai_exact", "hh_exact", "ai_qwk", "hh_qwk")},
                     "mean_r_all_dims": np.mean([per_dim[d]["r_final"] for d in S.DIMENSIONS])})

    summary = pd.DataFrame(rows)
    dims = pd.DataFrame(dim_rows)
    dims.to_csv(S.RESULTS / "pilot-by-dimension.csv", index=False)

    fmt = lambda x: f"{x:.2f}"
    lines = ["# Pilot report (50 training essays)", "",
             "Pipeline check, not a result: 50 essays is too few for conclusions. Built by scripts/pilot_report.py.", "",
             "## Overall score", "",
             "| Judge | Scored | Cost per essay | AI mean (SD) | Human mean (SD) | r with final score | "
             "Exact match with one grader: AI / human-human | QWK with one grader: AI / human-human | "
             "Mean r, all 7 scores |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in summary.itertuples():
        lines.append(f"| {r.judge} | {r.scored} | ${r.cost_per_essay:.4f} | {fmt(r.ai_mean)} ({fmt(r.ai_sd)}) | "
                     f"{fmt(r.human_mean)} ({fmt(r.human_sd)}) | {fmt(r.r_final)} | "
                     f"{r.ai_exact:.0%} / {r.hh_exact:.0%} | {fmt(r.ai_qwk)} / {fmt(r.hh_qwk)} | {fmt(r.mean_r_all_dims)} |")
    lines += ["", "## Average score by dimension (AI minus human final score)", "",
              "| Judge | " + " | ".join(S.DIMENSIONS) + " |", "|---|" + "---|" * len(S.DIMENSIONS)]
    for judge in summary.judge:
        d = dims[dims.judge == judge].set_index("dimension")
        lines.append(f"| {judge} | " + " | ".join(f"{d.loc[x, 'ai_mean'] - d.loc[x, 'human_mean']:+.2f}"
                                                  for x in S.DIMENSIONS) + " |")
    lines += ["", "## Correlation with the final score, by dimension", "",
              "| Judge | " + " | ".join(S.DIMENSIONS) + " |", "|---|" + "---|" * len(S.DIMENSIONS)]
    for judge in summary.judge:
        d = dims[dims.judge == judge].set_index("dimension")
        lines.append(f"| {judge} | " + " | ".join(fmt(d.loc[x, "r_final"]) for x in S.DIMENSIONS) + " |")
    (S.RESULTS / "pilot-report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

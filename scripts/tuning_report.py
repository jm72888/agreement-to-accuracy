"""
Step 5e: compare the prompt-tuning runs on the 300 tuning essays and apply the tuning rule.

The rule (fixed in process.md before any tuning run, 2026-12-10):
  - Score = mean QWK with a single human grader, averaged over all seven scores.
  - Sonnet decides the wording (main-v1 or main-v2) for every judge; Sonnet and Haiku each get their
    own effort setting (low or high).
  - If the best option is within 0.02 of a simpler one, take the simpler one (v1 before v2, low
    before high).

Run (from the study folder):  python scripts/tuning_report.py
"""

import json

import numpy as np
import pandas as pd

import scoring as S
from pilot_report import qwk
from prepare_samples import load

MARGIN = 0.02
OPTIONS = [("v1", "low"), ("v1", "high"), ("v2", "low"), ("v2", "high")]   # simplest first


def judge_stats(ai, h):
    """Mean QWK (AI vs each single grader) and other summaries, over the seven scores."""
    out = {}
    for d in S.DIMENSIONS:
        both = h[[f"{d}_1", f"{d}_2", d]].join(ai[d].rename("ai"), how="inner").dropna()
        out[d] = {"qwk": (qwk(both.ai, both[f"{d}_1"]) + qwk(both.ai, both[f"{d}_2"])) / 2,
                  "r": both.ai.corr(both[d]), "bias": both.ai.mean() - both[d].mean(), "n": len(both),
                  "hh_qwk": qwk(both[f"{d}_1"], both[f"{d}_2"])}
    return out


def pick(scores):
    """Apply the rule: best score, unless a simpler option is within MARGIN of it."""
    best = max(scores.values())
    for opt in OPTIONS:
        if opt in scores and scores[opt] >= best - MARGIN:
            return opt


def main():
    humans, _ = load()
    h = humans.set_index("text_id_kaggle")
    ids = pd.read_csv(S.DATA / "samples" / "tuning.csv", dtype={"text_id_kaggle": str}).text_id_kaggle
    h = h.loc[ids]
    ledger = json.loads((S.RESULTS / "batches.json").read_text())

    rows, table = {}, []
    for model in ("sonnet", "haiku"):
        for v, e in OPTIONS:
            run = f"tune-{model}-{v}-{e}"
            ai = pd.read_csv(S.RESULTS / "scores" / f"{run}.csv", dtype={"item_id": str}).set_index("item_id")
            st = judge_stats(ai, h)
            mean_qwk = np.mean([st[d]["qwk"] for d in S.DIMENSIONS])
            rows[(model, v, e)] = mean_qwk
            table.append({"run": run, "scored": len(ai), "mean_qwk_7": mean_qwk,
                          "overall_qwk": st["Overall"]["qwk"], "overall_r": st["Overall"]["r"],
                          "overall_bias": st["Overall"]["bias"],
                          "mean_bias_7": np.mean([st[d]["bias"] for d in S.DIMENSIONS]),
                          "cost": ledger[run].get("actual_cost", 0)})
    hh = np.mean([judge_stats(ai, h)[d]["hh_qwk"] for d in S.DIMENSIONS])

    wording = pick({(v, "low"): max(rows[("sonnet", v, e)] for e in ("low", "high")) for v in ("v1", "v2")})[0]
    effort = {m: pick({(wording, e): rows[(m, wording, e)] for e in ("low", "high")})[1]
              for m in ("sonnet", "haiku")}

    df = pd.DataFrame(table)
    lines = ["# Prompt tuning report (300 training essays)", "",
             "Built by scripts/tuning_report.py. Rule fixed in process.md before the runs.", "",
             "| Run | Scored | Mean QWK, 7 scores | Overall QWK | Overall r | Overall bias | Mean bias, 7 | Cost |",
             "|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        lines.append(f"| {r.run} | {r.scored} | {r.mean_qwk_7:.3f} | {r.overall_qwk:.2f} | {r.overall_r:.2f} | "
                     f"{r.overall_bias:+.2f} | {r.mean_bias_7:+.2f} | ${r.cost:.2f} |")
    lines += ["", f"Two human graders with each other, same essays: mean QWK {hh:.3f}.", "",
              f"**Decision by the rule:** wording main-{wording}; Sonnet effort {effort['sonnet']}; "
              f"Haiku effort {effort['haiku']}. Opus and Fable stay at low effort."]
    (S.RESULTS / "tuning-report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

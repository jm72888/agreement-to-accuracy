"""Exploratory follow-up to RQ6 on PERSUADE: the English-learner gap (added 2026-12-11, after the gap was seen).

Questions:
  1. Where does the gap come from? Raw error (AI minus final score) vs error at the same final score, and the
     gap at each score level.
  2. Does it survive other explanations? Disability and economic status (they overlap with English-learner
     status), essay length, essay topic (prompt), and the sample weights.
  3. Do surface errors explain it? Two rough measures: share of words that are not real English words
     (wordfreq Zipf frequency under 1.5, which catches misspellings), and share of sentences that start
     with a lowercase letter.

All numbers weighted back to the full test half (the sample was drawn by group). Standard errors are HC3.
Nothing here is pre-registered: it's labelled exploratory everywhere it's reported.

Writes results/persuade-el-deep-dive.md.
Run (from the study folder):  python scripts/persuade_el_deep_dive.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from wordfreq import zipf_frequency

ROOT = Path(__file__).resolve().parent.parent
JUDGES = ["sonnet", "haiku", "opus", "fable", "qwen"]
NAMES = {"sonnet": "Sonnet", "haiku": "Haiku", "opus": "Opus", "fable": "Fable", "qwen": "Qwen"}


def load():
    d = pd.read_csv(ROOT / "data" / "samples" / "persuade.csv").set_index("text_id_kaggle")
    for j in JUDGES:
        sc = pd.read_csv(ROOT / "results" / "scores" / f"persuade-{j}.csv", dtype={"item_id": str})
        d[j] = sc[sc.repeat == 1].drop_duplicates("item_id").set_index("item_id").Holistic.reindex(d.index)
    d["el"] = (d.ell_status == "Yes").astype(float)
    d["dis"] = (d.student_disability_status == "Identified as having disability").astype(float)
    d["eco"] = (d.economically_disadvantaged == "Economically disadvantaged").astype(float)
    d["log_words"] = np.log(d.essay_word_count)
    d["hs"] = d.human_score.astype(float)
    known = {}

    def misspelled(text):
        words = [w.strip("'").lower() for w in re.findall(r"[A-Za-z']+", text)]
        words = [w for w in words if len(w) > 1]
        for w in words:
            if w not in known:
                known[w] = zipf_frequency(w, "en") < 1.5
        return 100 * sum(known[w] for w in words) / max(len(words), 1)

    def lowercase_starts(text):
        sents = [s for s in re.split(r"[.!?]\s+", text.strip()) if s]
        return 100 * np.mean([s[0].islower() for s in sents])

    d["misspelled"] = d.text.map(misspelled)
    d["lower_start"] = d.text.map(lowercase_starts)
    return d


def wmean(x, w):
    return float(np.average(x, weights=w))


def el_gap(d, judge, controls, prompt_fe=False, weighted=True):
    X = d[["hs", "el"] + controls].astype(float)
    if prompt_fe:
        X = pd.concat([X, pd.get_dummies(d.prompt_name, drop_first=True, dtype=float)], axis=1)
    X = sm.add_constant(X)
    y = d[judge] - d.hs
    fit = (sm.WLS(y, X, weights=d.weight) if weighted else sm.OLS(y, X)).fit(cov_type="HC3")
    return fit.params["el"], fit.bse["el"]


def main():
    d = load()
    el, ne = d[d.el == 1], d[(d.el == 0) & d.ell_status.notna()]
    L = ["# PERSUADE: the English-learner gap, in depth (exploratory)", "",
         "Built by scripts/persuade_el_deep_dive.py. Added 2026-12-11 after the RQ6 gap was seen, so everything "
         "here is exploratory. Non-English-learner numbers are weighted back to the full test half. "
         f"English learners: {len(el)} essays; others: {len(ne)} (25 essays with unknown status left out).", "",
         "## Who the English learners are", "",
         "| | English learners | Others (weighted) |", "|---|---|---|",
         f"| Final (human) score, mean | {el.hs.mean():.2f} | {wmean(ne.hs, ne.weight):.2f} |",
         f"| Words, mean | {el.essay_word_count.mean():.0f} | {wmean(ne.essay_word_count, ne.weight):.0f} |",
         f"| Misspelled words, % | {el.misspelled.mean():.2f} | {wmean(ne.misspelled, ne.weight):.2f} |",
         f"| Sentences starting lowercase, % | {el.lower_start.mean():.1f} | {wmean(ne.lower_start, ne.weight):.1f} |",
         f"| Economically disadvantaged, % | {100 * el.eco.mean():.0f} | {100 * wmean(ne.eco, ne.weight):.0f} |",
         f"| Identified disability, % | {100 * el.dis.mean():.0f} | {100 * wmean(ne.dis, ne.weight):.0f} |", "",
         "Final scores, English learners: " + ", ".join(f"{s}: {n}" for s, n in el.hs.astype(int).value_counts().sort_index().items())
         + " (none scored 6).", "",
         "## 1. Raw error vs error at the same score", "",
         "Raw = AI minus final score, averaged. 'Same score' = the RQ6 gap (controls for the final score).", "",
         "| Judge | AI mean, EL | Final mean, EL | Raw error, EL | Raw error, others | Gap at same score |",
         "|---|---|---|---|---|---|"]
    for j in JUDGES:
        g, se = el_gap(d, j, [])
        L.append(f"| {NAMES[j]} | {el[j].mean():.2f} | {el.hs.mean():.2f} | {(el[j] - el.hs).mean():+.2f} | "
                 f"{wmean(ne[j] - ne.hs, ne.weight):+.2f} | {g:+.2f} (± {1.96 * se:.2f}) |")
    L += ["", "### Error at each final-score level (AI minus final score)", "",
          "| Judge | Score 2 (EL 24) | Score 3 (EL 43) | Score 4 (EL 25) | Score 5 (EL 6) |", "|---|---|---|---|---|"]
    for j in JUDGES:
        cells = []
        for s in (2, 3, 4, 5):
            a, b = el[el.hs == s], ne[ne.hs == s]
            cells.append(f"{(a[j] - s).mean():+.2f} vs {wmean(b[j] - s, b.weight):+.2f}")
        L.append(f"| {NAMES[j]} | " + " | ".join(cells) + " |")
    L += ["", "Each cell: English learners vs others. Score 5 has only 6 English-learner essays.", "",
          "### How often the AI is a full point or more below the final score", "",
          "| Judge | EL: 1+ below | Others: 1+ below | EL: 2+ below | Others: 2+ below |", "|---|---|---|---|---|"]
    for j in JUDGES:
        e1, n1 = el[j] - el.hs, ne[j] - ne.hs
        L.append(f"| {NAMES[j]} | {100 * (e1 <= -1).mean():.0f}% | {100 * wmean(n1 <= -1, ne.weight):.0f}% | "
                 f"{100 * (e1 <= -2).mean():.0f}% | {100 * wmean(n1 <= -2, ne.weight):.0f}% |")
    L += ["", "## 2. Does the gap survive other explanations?", "",
          "Gap at the same final score (points), adding controls one set at a time. ± = 95% interval.", "",
          "| Judge | As in RQ6 | + disability, economic | + length | + topic | + all three | Unweighted |",
          "|---|---|---|---|---|---|---|"]
    for j in JUDGES:
        cells = [el_gap(d, j, []), el_gap(d, j, ["dis", "eco"]), el_gap(d, j, ["log_words"]),
                 el_gap(d, j, [], prompt_fe=True), el_gap(d, j, ["dis", "eco", "log_words"], prompt_fe=True)]
        uw = el_gap(d, j, [], weighted=False)
        L.append(f"| {NAMES[j]} | " + " | ".join(f"{g:+.2f} (± {1.96 * se:.2f})" for g, se in cells) + f" | {uw[0]:+.2f} |")
    L += ["", "## 3. Do surface errors explain it?", "",
          "| Judge | Gap, as in RQ6 | + misspellings | + misspellings, lowercase starts |", "|---|---|---|---|"]
    for j in JUDGES:
        cells = [el_gap(d, j, []), el_gap(d, j, ["misspelled"]), el_gap(d, j, ["misspelled", "lower_start"])]
        L.append(f"| {NAMES[j]} | " + " | ".join(f"{g:+.2f} (± {1.96 * se:.2f})" for g, se in cells) + " |")
    L += ["", "These are rough measures: they catch spelling and capitals, not grammar, word choice or phrasing.", ""]
    (ROOT / "results" / "persuade-el-deep-dive.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()

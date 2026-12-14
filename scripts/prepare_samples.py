"""
Step 5a: draw every sample the study uses, once, with a fixed random seed.

What this script does, in plain English:
  1. Loads the ELLIPSE essays and links each one to its two graders' own scores.
  2. Applies the data rules (below) and drops essays we shouldn't use.
  3. Draws the samples from the analysis plan (section 4):
       - main sample: every usable test essay (2,518; was a 1,500 draw until 2026-12-10)
       - core set: 500 of those (planned as the set all five judges score; in the end every judge
         scored all 2,518, so the core set is now the pool for the next two sets and the reason
         Opus's and Fable's main runs come in two parts, core + rest)
       - repeat-run set: 300 of the core set (Sonnet scores them several times; the other judges
         100 of them)
       - memory-check set: 100 of the core set
       - stress-test originals: 200 training essays scored 3 to 4 (50 of them in the core set)
       - pilot (50), prompt tuning (300) and calibration (100): training essays
  4. Saves each sample as a CSV in data/samples/ and writes a short report.

The training and test halves never mix: anything used to tune or calibrate comes from training
essays, and every reported result comes from test essays (or edited training essays).

Data rules (logged in process.md, 2026-12-10):
  - A score of 0 isn't on the 1-5 rubric. The corpus authors treated it as "no score" (an essay
    scored 0 and 3 has a final score of 3.0), so we do the same: 0 becomes missing.
  - Essays a grader flagged as containing identifying information are left out of every sample.

Run (from the study folder):  python scripts/prepare_samples.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

STUDY = Path(__file__).resolve().parent.parent
DATA = STUDY / "data" / "ellipse"
OUT = STUDY / "data" / "samples"
SEED = 20261210                      # fixed, so the samples are the same every time
TRAITS = ["Overall", "Cohesion", "Syntax", "Vocabulary", "Phraseology", "Grammar", "Conventions"]


def load():
    """Final essays joined to each grader's own scores, with the data rules applied."""
    raw = pd.read_csv(DATA / "ellipsis_raw_rater_scores_anon_all_essay.csv")
    train = pd.read_csv(DATA / "original" / "ELLIPSE_Final_github_train.csv")
    test = pd.read_csv(DATA / "ELLIPSE_Final_github_test.csv")
    final = pd.concat([train.assign(split="train"), test.assign(split="test")])
    for d in (raw, final):
        d["text_id_kaggle"] = d["text_id_kaggle"].astype(str)
    df = final.merge(raw.drop(columns=["Text"]), on="text_id_kaggle", how="inner")

    # Rule 1: a 0 means "no score".
    for t in TRAITS:
        for k in (1, 2):
            df.loc[df[f"{t}_{k}"] == 0, f"{t}_{k}"] = np.nan
    # Rule 2: leave out essays flagged as containing identifying information.
    flagged = (df.Identifying_Info_1 == 1) | (df.Identifying_Info_2 == 1)
    return df[~flagged].copy(), int(flagged.sum())


def band(overall):
    """Score band used for stratifying: low (2.0 and below), middle, high (4.5 and above)."""
    return np.where(overall <= 2.0, "low", np.where(overall >= 4.5, "high", "middle"))


def take(pool, n, seed, by="prompt"):
    """Draw n essays from pool, spread across prompts in proportion to how common each prompt is."""
    if n >= len(pool):
        return pool
    share = pool[by].value_counts() / len(pool) * n
    counts = share.astype(int)
    # Give the leftover places to the prompts with the largest remainders.
    for p in (share - counts).sort_values(ascending=False).index[: n - counts.sum()]:
        counts[p] += 1
    parts = [pool[pool[by] == p].sample(c, random_state=seed) for p, c in counts.items() if c]
    return pd.concat(parts)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, n_flagged = load()
    df["band"] = band(df.Overall)
    test = df[df.split == "test"]
    train = df[df.split == "train"]

    # --- Main sample (test): every rare essay, plus a prompt-balanced draw from the middle. ---
    low, high, mid = (test[test.band == b] for b in ("low", "high", "middle"))
    main_mid = take(mid, 1500 - len(low) - len(high), SEED)
    main_s = pd.concat([low, high, main_mid])
    # Weights put results back on the real mix of scores in the test half.
    real = test.band.value_counts(normalize=True)
    drawn = main_s.band.value_counts(normalize=True)
    main_s["weight"] = main_s.band.map(real / drawn)

    # --- Core set (500 of main): all high essays, 100 low, the rest middle. ---
    core = pd.concat([
        main_s[main_s.band == "high"],
        take(main_s[main_s.band == "low"], 100, SEED + 1),
    ])
    core = pd.concat([core, take(main_s[main_s.band == "middle"], 500 - len(core), SEED + 2)])
    core_real = core.band.value_counts(normalize=True)
    main_s["in_core"] = main_s.text_id_kaggle.isin(core.text_id_kaggle)
    main_s["core_weight"] = np.where(main_s.in_core, main_s.band.map(real / core_real), np.nan)

    # --- Repeat-run (300) and memory-check (100) sets, both inside the core set. ---
    core_rows = main_s[main_s.in_core]
    repeat = take(core_rows, 300, SEED + 3)
    memory = take(core_rows, 100, SEED + 4)
    main_s["in_repeat"] = main_s.text_id_kaggle.isin(repeat.text_id_kaggle)
    main_s["in_memory"] = main_s.text_id_kaggle.isin(memory.text_id_kaggle)
    # Added 2026-12-10 (host): 100 of the repeat-run essays, re-scored by every judge (not just Sonnet).
    # Drawn last, with its own seed, so none of the samples above change.
    repeat_all = take(main_s[main_s.in_repeat], 100, SEED + 10)
    main_s["in_repeat_all"] = main_s.text_id_kaggle.isin(repeat_all.text_id_kaggle)

    # --- Changed 2026-12-10 (host): the main sample is now EVERY usable test essay (2,518), not 1,500. ---
    # The 1,500 draw above is kept exactly as it was, because the core, repeat and memory-check sets were
    # drawn from it (and the memory check has already run). The other test essays are simply added.
    # Every test essay is in, so results need no sampling weights; the core set keeps its weights.
    flags = ["in_core", "core_weight", "in_repeat", "in_memory", "in_repeat_all"]
    main_s["in_draw_1500"] = True
    rest = test[~test.text_id_kaggle.isin(main_s.text_id_kaggle)].copy()
    rest["in_draw_1500"] = False
    for f in flags:
        rest[f] = np.nan if f == "core_weight" else False
    main_s = pd.concat([main_s, rest])
    main_s["weight"] = 1.0

    # --- Training-half samples, kept separate from each other. ---
    used = set()

    def train_draw(pool, n, seed):
        pool = pool[~pool.text_id_kaggle.isin(used)]
        s = take(pool, n, seed)
        used.update(s.text_id_kaggle)
        return s

    stress = train_draw(train[train.Overall.between(3, 4)], 200, SEED + 5)
    stress["in_core"] = stress.text_id_kaggle.isin(take(stress, 50, SEED + 6).text_id_kaggle)
    pilot = train_draw(train, 50, SEED + 7)
    tuning = train_draw(train, 300, SEED + 8)
    calibration = train_draw(train, 100, SEED + 9)
    # Added 2026-12-10 (host): memory check on openly posted training essays, to compare with the test
    # essays' result. Drawn last, from training essays nothing else uses, so no other sample changes.
    memory_train = train_draw(train, 100, SEED + 11)

    # --- Save. Only IDs and a few labels; the essay text stays in the original files. ---
    keep = ["text_id_kaggle", "split", "prompt", "Overall", "band"]
    main_s[keep + ["weight", "in_core", "core_weight", "in_repeat", "in_memory", "in_repeat_all", "in_draw_1500"]].to_csv(OUT / "main.csv", index=False)
    stress[keep + ["in_core"]].to_csv(OUT / "stress_originals.csv", index=False)
    for name, s in [("pilot", pilot), ("tuning", tuning), ("calibration", calibration),
                    ("memory_train", memory_train)]:
        s[keep].to_csv(OUT / f"{name}.csv", index=False)

    # --- Report: counts, and a check that every grader appears in the main and core samples. ---
    def raters(s):
        return pd.concat([s.Rater_1, s.Rater_2]).nunique()

    all_raters = raters(df)
    lines = [
        "# Sampling report", "",
        f"Seed {SEED}. Built by scripts/prepare_samples.py.", "",
        f"- Essays after data rules: {len(df):,} ({n_flagged} flagged for identifying information left out)",
        f"- Test half usable: {len(test):,}; training half usable: {len(train):,}",
        f"- Graders in the data: {all_raters}", "",
        "| Sample | Essays | Low / middle / high | Graders present |",
        "|---|---|---|---|",
    ]
    for name, s in [("Main (test, every usable essay)", main_s), ("Original 1,500 draw", main_s[main_s.in_draw_1500]), ("Core set", main_s[main_s.in_core]),
                    ("Repeat runs", main_s[main_s.in_repeat]),
                    ("Repeat runs, every judge", main_s[main_s.in_repeat_all]), ("Memory check", main_s[main_s.in_memory]),
                    ("Stress-test originals (train)", stress), ("Stress test, core 50", stress[stress.in_core]),
                    ("Pilot (train)", pilot), ("Tuning (train)", tuning), ("Calibration (train)", calibration),
                    ("Memory check (train)", memory_train)]:
        b = s.band.value_counts()
        lines.append(f"| {name} | {len(s):,} | {b.get('low', 0)} / {b.get('middle', 0)} / {b.get('high', 0)} | {raters(s)} |")
    lines += ["", "Bands: low = Overall 2.0 and below, high = 4.5 and above (final two-grader average).",
              "The main and core samples include every high-scoring test essay and extra low-scoring ones;",
              "Since 2026-12-10 the main sample is every usable test essay, so it needs no weights; the core set",
              "keeps its weight column (core_weight) because it over-represents high and low essays."]
    (OUT / "sampling-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

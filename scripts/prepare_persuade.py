"""Draw the 500-essay PERSUADE 2.0 check sample (plan sections 3-4; decisions logged 2026-12-10, host).

Rules:
  - Test half of PERSUADE 2.0 (released in a password zip, like the ELLIPSE test half).
  - Independent essays only (opinion essays like ELLIPSE; no reading passage needed).
  - Leave out any essay that is also in ELLIPSE (same text), so no essay counts twice.
  - Oversample the two groups the fairness check needs (100+ essays each):
        stratum "ell"        English learners (any disability status): all of them (103; the planned
                             150 don't exist once ELLIPSE essays are removed, since ELLIPSE is English
                             learners' writing)
        stratum "disability" students with a disability who aren't English learners: 150 essays
        stratum "other"      everyone else, including unknown status: the rest of the 500
    Each essay's weight = essays in its stratum / essays drawn from it, so weighted results describe
    all independent test essays.
  - IDs: essay_id_comp (the essay_id column was turned into scientific notation by a spreadsheet).

Writes data/samples/persuade.csv (ID, text, human score, groups, stratum, weight). The counts print
here and are logged in process.md.

Run (from the study folder):  python -I scripts/prepare_persuade.py
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from scoring import load_texts  # noqa: E402

SEED = 20261210 + 20
SIZES = {"ell": "all", "disability": 150, "other": "rest"}
TOTAL = 500
KEEP = ["essay_id_comp", "full_text", "holistic_essay_score", "prompt_name", "gender", "grade_level",
        "ell_status", "race_ethnicity", "economically_disadvantaged", "student_disability_status",
        "essay_word_count"]


def norm(s):
    return re.sub(r"\W+", " ", str(s).lower()).strip()[:300]


def main():
    t = pd.read_csv(ROOT / "data" / "persuade" / "original" / "persuade_corpus_2.0_test.csv",
                    dtype=str, low_memory=False)
    t = t[t.task == "Independent"].drop_duplicates("essay_id_comp")[KEEP]
    ellipse = {norm(v) for v in load_texts().values()}
    in_ellipse = t.full_text.map(norm).isin(ellipse)
    print(f"Independent test essays: {len(t)}; also in ELLIPSE (dropped): {in_ellipse.sum()}")
    t = t[~in_ellipse].copy()

    ell = t.ell_status.str.strip() == "Yes"
    dis = t.student_disability_status == "Identified as having disability"
    t["stratum"] = "other"
    t.loc[dis & ~ell, "stratum"] = "disability"
    t.loc[ell, "stratum"] = "ell"

    parts = []
    for name, n in SIZES.items():
        pool = t[t.stratum == name]
        if n == "all":
            n = len(pool)
        elif n == "rest":
            n = TOTAL - sum(len(p) for p in parts)
        draw = pool.sample(n=n, random_state=SEED)
        draw = draw.assign(weight=len(pool) / n)
        print(f"  {name:10} pool {len(pool):5}  drawn {n}  weight {len(pool) / n:.2f}")
        parts.append(draw)
    s = pd.concat(parts).sample(frac=1, random_state=SEED)
    s = s.rename(columns={"essay_id_comp": "text_id_kaggle", "full_text": "text",
                          "holistic_essay_score": "human_score"})
    out = ROOT / "data" / "samples" / "persuade.csv"
    s.to_csv(out, index=False)
    print(f"Wrote {len(s)} essays to {out.relative_to(ROOT)}")
    print(f"  English learners: {(s.ell_status.str.strip() == 'Yes').sum()}, "
          f"with a disability: {(s.student_disability_status == 'Identified as having disability').sum()}")
    print("  Human score counts:", s.human_score.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()

"""English-learner follow-up, part 1: draw more PERSUADE essays from the training half (analysis-plan.md,
RQ6, added 2026-12-11, host approved).

Rules (same as prepare_persuade.py where they overlap):
  - Training half of PERSUADE 2.0, independent (opinion) essays only.
  - Leave out any essay also in ELLIPSE, or with the same text as an essay in the test-half check sample.
  - stratum "ell":   every English learner left (177)
    stratum "other": 350 drawn at random from students known not to be English learners
    Each essay's weight = essays in its stratum / essays drawn from it.

Writes data/samples/persuade_train.csv (same columns as persuade.csv).
Run (from the study folder):  python -I scripts/prepare_persuade_train.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_persuade import KEEP, norm  # noqa: E402
from scoring import load_texts  # noqa: E402

SEED = 20261211
N_OTHER = 350


def main():
    t = pd.read_csv(ROOT / "data" / "persuade" / "original" / "persuade_corpus_2.0_train.csv",
                    dtype=str, low_memory=False)
    t = t[t.task == "Independent"].drop_duplicates("essay_id_comp")[KEEP]
    seen = {norm(v) for v in load_texts().values()}
    seen |= set(pd.read_csv(ROOT / "data" / "samples" / "persuade.csv").text.map(norm))
    drop = t.full_text.map(norm).isin(seen)
    print(f"Independent training essays: {len(t)}; also in ELLIPSE or the test sample (dropped): {drop.sum()}")
    t = t[~drop].copy()
    status = t.ell_status.str.strip()
    ell, other = t[status == "Yes"], t[status == "No"]
    parts = [ell.assign(stratum="ell", weight=1.0),
             other.sample(n=N_OTHER, random_state=SEED).assign(stratum="other", weight=len(other) / N_OTHER)]
    print(f"  ell    pool {len(ell):5}  drawn {len(ell)}  weight 1.00")
    print(f"  other  pool {len(other):5}  drawn {N_OTHER}  weight {len(other) / N_OTHER:.2f}")
    s = pd.concat(parts).sample(frac=1, random_state=SEED)
    s = s.rename(columns={"essay_id_comp": "text_id_kaggle", "full_text": "text",
                          "holistic_essay_score": "human_score"})
    out = ROOT / "data" / "samples" / "persuade_train.csv"
    s.to_csv(out, index=False)
    print(f"Wrote {len(s)} essays to {out.relative_to(ROOT)}")
    print("  Human scores, English learners:", s[s.stratum == "ell"].human_score.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()

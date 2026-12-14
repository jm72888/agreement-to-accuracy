"""Build the public release folder (paper, code, plan, results, essay IDs and model scores) - LOCAL ONLY.

Host decision 2026-12-14: publish essay IDs and each model's scores with the code; never publish essay text
(original, edited or corrected). This script copies what may be shared into public-release/ and then checks:
  - no file contains a long run of prose (essay text),
  - no essay flagged by a rater as containing identifying information appears anywhere,
  - no API key, email address or private path.
It does not upload anything. Posting needs the host's go-ahead.

Run (from the study folder):  python -I scripts/build_public_release.py
"""
import re
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public-release"
TEXT_COLS = {"text", "original_text", "full_text", "Text", "continuation", "changes"}
SKIP_SCRIPTS = {"build_visual_map.py"}  # internal project map, not part of the study


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def strip_csv(src, dst):
    d = pd.read_csv(src, dtype=str, keep_default_na=False)
    d = d.drop(columns=[c for c in d.columns if c in TEXT_COLS])
    dst.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(dst, index=False)


CONTACT_EMAIL = "jm72888" + "@gmail.com"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    # paper, plan, rubrics, readme
    for name in ("paper.md", "paper.pdf", "paper.html"):
        if (ROOT / "paper" / name).exists():
            copy(ROOT / "paper" / name, OUT / "paper" / name)
    copy(ROOT / "public-release-readme.md", OUT / "README.md")
    copy(ROOT / "public-release-license-mit.txt", OUT / "LICENSE")
    copy(ROOT / "public-release-license-data.md", OUT / "LICENSE-DATA.md")
    copy(ROOT / "analysis-plan.md", OUT / "analysis-plan.md")
    for f in (ROOT / "rubric").iterdir():
        copy(f, OUT / "rubric" / f.name)

    # code
    for f in sorted((ROOT / "scripts").glob("*.py")):
        if f.name not in SKIP_SCRIPTS:
            copy(f, OUT / "scripts" / f.name)

    # results: reports, tables, figures, scores, failures, cost ledger; memory without the model's continuations
    R = ROOT / "results"
    for f in R.iterdir():
        if f.is_file() and f.suffix in {".md", ".json"}:
            copy(f, OUT / "results" / f.name)
        elif f.is_file() and f.suffix == ".csv":
            strip_csv(f, OUT / "results" / f.name)
    for sub in ("figures", "scores", "failures"):
        for f in (R / sub).iterdir():
            if f.suffix == ".csv":
                strip_csv(f, OUT / "results" / sub / f.name)
            else:
                copy(f, OUT / "results" / sub / f.name)
    for f in (R / "memory").glob("*.csv"):
        strip_csv(f, OUT / "results" / "memory" / f.name)

    # samples: essay IDs and sample membership only (no text); stress key without the change log
    D = ROOT / "data"
    copy(D / "samples" / "sampling-report.md", OUT / "data" / "samples" / "sampling-report.md")
    for f in sorted((D / "samples").glob("*.csv")):
        strip_csv(f, OUT / "data" / "samples" / f.name)
    strip_csv(D / "stress" / "stress-key.csv", OUT / "data" / "stress-key.csv")

    check()


def check():
    raw = pd.read_csv(ROOT / "data" / "ellipse" / "ellipsis_raw_rater_scores_anon_all_essay.csv", dtype=str)
    flagged = set(raw.loc[(raw.Identifying_Info_1 == "1") | (raw.Identifying_Info_2 == "1"), "text_id_kaggle"].dropna())
    prose = re.compile(r"[A-Za-z][A-Za-z ,;'’.!?-]{400,}")
    # API keys, any email address, and absolute home-folder paths. This script itself holds the patterns,
    # so it is skipped by name.
    secret = re.compile("sk" + r"-ant-|[\w.+-]+@[\w-]+\.(?:com|org|edu|net)\b|/" + "Users/")
    problems, n = [], 0
    for f in OUT.rglob("*"):
        if not f.is_file() or f.suffix in {".png", ".pdf"} or f.name == Path(__file__).name:
            continue
        n += 1
        t = f.read_text(errors="ignore")
        rel = f.relative_to(OUT)
        if f.suffix in {".csv", ".json"} and prose.search(t):
            problems.append(f"{rel}: long prose run (possible essay text)")
        # The author's contact address is allowed on the paper's title page only (host approved 2026-12-14).
        check = t.replace(CONTACT_EMAIL, "") if rel.parts[0] == "paper" else t
        if secret.search(check):
            problems.append(f"{rel}: key, email or private path")
        hits = [i for i in flagged if i in t]
        if hits:
            problems.append(f"{rel}: {len(hits)} flagged essay IDs")
    print(f"public-release/: {n} text files checked, {len(flagged)} flagged IDs searched for.")
    print("\n".join(problems) if problems else "No problems found.")


if __name__ == "__main__":
    main()

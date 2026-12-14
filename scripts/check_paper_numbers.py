"""Check every decimal number in paper/paper.md against the results files.

For each number in the paper (e.g. .581, -0.045, 0.87, 91.7%), look for it in results/*.md and
results/*.csv, data/samples/sampling-report.md and literature-notes.md, allowing a leading 0, either
sign, and up to 3 decimals of rounding. Prints the numbers it could not find, with the line they're on,
so a person can check those by hand. Writes paper/number-check.md.
Run (from the study folder):  python scripts/check_paper_numbers.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
paper = (ROOT / "paper" / "paper.md").read_text()
body = paper.split("## References")[0]

sources = list((ROOT / "results").glob("*.md")) + list((ROOT / "results").glob("*.csv"))
sources += [ROOT / "data" / "samples" / "sampling-report.md", ROOT / "literature-notes.md", ROOT / "analysis-plan.md"]
NUM = re.compile(r"(?<![\w.])[−+-]?\d*\.\d+")
found = set()
for s in sources:
    if s.exists():
        for m in NUM.finditer(s.read_text(errors="ignore").replace("−", "-")):
            try:
                v = abs(float(m.group()))
            except ValueError:
                continue
            found.add(round(v, 3))
            found.add(round(v, 2))
            found.add(round(v, 1))

missing, checked = [], 0
for i, line in enumerate(body.splitlines(), 1):
    for m in NUM.finditer(line.replace("−", "-")):
        txt = m.group()
        v = abs(float(txt))
        dec = len(txt.split(".")[1])
        checked += 1
        if round(v, dec) not in found:
            missing.append((i, txt, line.strip()[:110]))

out = [f"# Paper number check", "", f"Numbers checked: {checked}. Not found in the results files: {len(missing)}.",
       "Each one below needs a hand check (it may be derived, e.g. a percentage or a difference).", "",
       "| Line | Number | Context |", "|---|---|---|"]
out += [f"| {i} | {n} | {c.replace('|', '/')} |" for i, n, c in missing]
(ROOT / "paper" / "number-check.md").write_text("\n".join(out) + "\n")
print("\n".join(out))

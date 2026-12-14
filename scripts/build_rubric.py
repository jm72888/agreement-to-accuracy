"""
Step 5b: turn the ELLIPSE rubric (a Word table) into clean files the scoring scripts can use.

What this script does, in plain English:
  1. Opens data/ellipse/original/ELL_Rubrics.docx (read-only; never changed).
  2. Reads the key-terms paragraphs and the 7-column scoring table (Overall + six skills, levels 5 to 1).
  3. Repairs only line-break damage from the Word layout (double spaces, words split across lines,
     such as "capitalizatio n"). The rubric's wording is not changed.
  4. Saves rubric/ellipse-rubric.json (for the code) and rubric/ellipse-rubric.md (for people to read).

Run (from the study folder):  python scripts/build_rubric.py
"""

import json
import re
from pathlib import Path

import docx

STUDY = Path(__file__).resolve().parent.parent
SOURCE = STUDY / "data" / "ellipse" / "original" / "ELL_Rubrics.docx"
OUT = STUDY / "rubric"

# Words the Word layout split in two. Checked by hand against the document.
SPLIT_WORDS = {"capitalizatio n": "capitalization", "inappropri ately": "inappropriately",
               "topic related": "topic-related"}


def clean(text):
    """Join wrapped lines and fix split words, keeping the rubric's own wording."""
    text = re.sub(r"\s+", " ", text).strip()
    for broken, fixed in SPLIT_WORDS.items():
        text = text.replace(broken, fixed)
    return text


def main():
    doc = docx.Document(SOURCE)
    paras = [clean(p.text) for p in doc.paragraphs if p.text.strip()]
    title, terms = paras[0], paras[1:]
    # Two definitions share one paragraph in the document; split them.
    split = []
    for t in terms:
        split += t.replace("collocations Collocations:", "collocations\nCollocations:").split("\n")
    # The three sentence types are sub-points of the line before them.
    terms = [("    " + t[1:].strip()) if t.startswith("-") else t for t in split]

    table = doc.tables[0]
    header = [clean(c.text) for c in table.rows[1].cells][1:]        # Overall, Cohesion, ... Conventions
    dims = {name: {} for name in header}
    for row in table.rows[2:]:
        cells = [clean(c.text) for c in row.cells]
        level = int(cells[0])
        for name, text in zip(header, cells[1:]):
            dims[name][str(level)] = text

    rubric = {
        "title": title,
        "source": "ELL_Rubrics.docx, ELLIPSE corpus (Crossley et al., 2023), CC BY 4.0",
        "scale": "Whole numbers 1 (lowest) to 5 (highest)",
        "key_terms": terms[1:] if terms[0].lower().startswith("key terms") else terms,
        "dimensions": [{"name": n, "type": "holistic" if n == "Overall" else "analytic",
                        "levels": dims[n]} for n in header],
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "ellipse-rubric.json").write_text(json.dumps(rubric, indent=2, ensure_ascii=False) + "\n")

    md = [f"# {title}", "", f"Source: {rubric['source']}. Rebuilt by scripts/build_rubric.py.", "",
          "## Key terms", ""] + [f"    - {t.strip()}" if t.startswith(" ") else f"- {t}"
                                  for t in rubric["key_terms"]] + [""]
    for d in rubric["dimensions"]:
        md += [f"## {d['name']} ({d['type']})", ""]
        md += [f"- **{lvl}:** {d['levels'][lvl]}" for lvl in ["5", "4", "3", "2", "1"]] + [""]
    (OUT / "ellipse-rubric.md").write_text("\n".join(md))
    print(f"Saved {len(rubric['dimensions'])} dimensions x 5 levels to {OUT}")


if __name__ == "__main__":
    main()

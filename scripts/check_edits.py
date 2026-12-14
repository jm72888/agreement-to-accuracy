"""Manipulation check for the stress-test edits (host, 2026-12-10, in place of the blind human check).

Question: did each edit change what we say it changes, and leave the rest alone? Answered with plain
text measures computed on every version and its original. No AI judgment is involved.

Measures (each version minus its original, averaged over essays):
  capital_starts    % of sentences that start with a capital letter          -> conventions
  punctuation       punctuation marks per 100 words                          -> conventions
  agreement_errors  "he are", "they is", "should to go" style patterns per 100 words  -> grammar
                    (a simple pattern count; it overlaps with the edit rules, so it checks that the
                    errors landed, not that they are the only kind possible)
  linkers           sentences that open with a linking word, per 100 sentences  -> cohesion
  order_kept        % of the original's neighbouring sentence pairs that still come one after the
                    other (each sentence found by its opening words, letters only, so edits inside a
                    sentence or to punctuation don't count as reordering)    -> cohesion
  rare_words        % of content words that are less common (Zipf frequency below 5, e.g.
                    "communicate" 4.4, "beneficial" 4.1, "talk" 5.6, "good" 6.1) -> vocabulary
  word_frequency    mean Zipf frequency of content words (higher = plainer)   -> vocabulary
                    (content words = all but the most common words, Zipf 6 and up, such as
                    "the", "is", "because")
  words             number of words                                          -> should barely move
  words_same        % of the original's words still present, in order        -> how much text changed

Writes results/stress-edit-check.md and results/stress-edit-check.csv.

Run (from the study folder):  python scripts/check_edits.py
"""
import difflib
import re
from pathlib import Path

import pandas as pd
from wordfreq import zipf_frequency

from make_edits import LINKER_RE, split_essay, sentence_slots

ROOT = Path(__file__).resolve().parent.parent

SUBJ_SG = r"(?:he|she|it|this|that|everyone|everybody|someone|somebody|nobody)"
SUBJ_PL = r"(?:they|we|you|i|people|students|kids|teachers|parents)"
AGREE_ERR = re.compile(
    rf"\b{SUBJ_SG} (?:are|were|have|do|don't|aren't|weren't)\b|\b{SUBJ_PL} (?:is|was|has|does|doesn't|isn't|wasn't)\b"
    r"|\b(?:can|could|will|would|should|must|might) to [a-z]+\b", re.I)


def words(text):
    return re.findall(r"[A-Za-z']+", text)


def sentences(text):
    paras, _ = split_essay(text)
    return [paras[p][0][s].strip() for p, s in sentence_slots(paras)]


def letters(s):
    return " ".join(re.findall(r"[a-z]+", s.lower()))


def order_kept(text, original):
    """Share of the original's neighbouring sentence pairs (both found) that still come one after the
    other with no other found sentence between them."""
    flat = " " + letters(text) + " "
    pos = []
    for s in sentences(original):
        w = letters(s).split()
        key = " " + " ".join(w[:6]) + " "
        p = flat.find(key) if len(w) >= 4 else -1
        if p < 0 and len(w) >= 8:
            key = " " + " ".join(w[-6:]) + " "
            p = flat.find(key)
        pos.append(p if p >= 0 else None)
    found = [(i, p) for i, p in enumerate(pos) if p is not None]
    by_pos = [i for i, _ in sorted(found, key=lambda x: x[1])]
    nxt = {a: b for a, b in zip(by_pos, by_pos[1:])}
    pairs = [(i, i + 1) for i in range(len(pos) - 1) if pos[i] is not None and pos[i + 1] is not None]
    return 100 * sum(nxt.get(a) == b for a, b in pairs) / max(len(pairs), 1)


def measures(text, original):
    w = words(text)
    n = max(len(w), 1)
    sents = sentences(text)
    ns = max(len(sents), 1)
    zipf = [z for z in (zipf_frequency(x.lower(), "en") for x in w) if z < 6]
    ow = [x.lower() for x in words(original)]
    same = difflib.SequenceMatcher(None, ow, [x.lower() for x in w], autojunk=False)
    return {
        "capital_starts": 100 * sum(s[:1].isupper() for s in sents) / ns,
        "punctuation": 100 * len(re.findall(r"[.,;:!?'\"’]", text)) / n,
        "agreement_errors": 100 * len(AGREE_ERR.findall(text)) / n,
        "linkers": 100 * sum(bool(LINKER_RE.match(s)) for s in sents) / ns,
        "order_kept": order_kept(text, original),
        "rare_words": 100 * sum(z < 5 for z in zipf) / max(len(zipf), 1),
        "word_frequency": sum(zipf) / max(len(zipf), 1),
        "words": len(w),
        "words_same": 100 * sum(b.size for b in same.get_matching_blocks()) / max(len(ow), 1),
    }


VERDICT = """## Verdict (written 2026-12-10 after reading the table, before any stress-test scores)

- **Grammar:** agreement-type errors rise with dose (light < medium < heavy); a few words go missing
  (dropped articles). Capitals, punctuation, linkers, sentence order and word rarity don't move. Passes.
- **Conventions:** sentences starting with a capital fall by about 10 / 28 / 58 points and punctuation
  falls with dose; nothing else moves beyond small side effects of sentences running together. Passes.
- **Cohesion:** sentence pairs left in their original order fall by about 31 / 58 / 73 points and opening
  linkers fall; spelling, punctuation, grammar and word rarity don't move. Passes.
- **Vocabulary:** less common content words fall with dose (about 0.5 / 1.2 / 1.8 points) and nothing
  else moves, so the edit is clean but small, as already noted (students use few hard words). Passes on
  direction and specificity; weak on size. Dose analysis uses the share actually changed.
- **Controls:** merged paragraphs and spacing change no word; the name swap changes only the names
  (the word count drops because "Generic_Name" counts as two words). Pass.

Limit: these are text measures, not a human reading. They show each edit changed its own target and left
the others alone; whether a human would score the edited essays lower is what the AI-vs-human results and
the edits' design (errors of the kind the rubric names) speak to."""


TARGETS = {"grammar": ["agreement_errors"], "conventions": ["capital_starts", "punctuation"],
           "cohesion": ["linkers", "order_kept"], "vocabulary": ["rare_words", "word_frequency"]}


def main():
    d = pd.read_csv(ROOT / "data" / "stress" / "stress-versions-with-text.csv", dtype={"original_id": str})
    d = d[d.scored]
    orig = d[d.edit == "original"].set_index("original_id").text
    rows = []
    for r in d.itertuples():
        m = measures(r.text, orig[r.original_id])
        base = measures(orig[r.original_id], orig[r.original_id])
        rows.append({"item_id": r.item_id, "original_id": r.original_id, "edit": r.edit, "dose": r.dose,
                     **{k: m[k] - base[k] if k != "words_same" else m[k] for k in m}})
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "stress-edit-check.csv", index=False)

    cols = list(TARGETS["conventions"] + TARGETS["grammar"] + TARGETS["cohesion"] + TARGETS["vocabulary"]
                + ["words", "words_same"])
    order = ["grammar", "conventions", "cohesion", "vocabulary", "names", "merged", "spacing"]
    doses = ["light", "medium", "heavy", "control"]
    g = df[df.edit != "original"].groupby(["edit", "dose"])[cols].mean().reset_index()
    g["_e"] = g.edit.map(order.index)
    g["_d"] = g.dose.map(doses.index)
    g = g.sort_values(["_e", "_d"])
    head = ["Capitals at sentence start (pts)", "Punctuation /100 words", "Agreement-type errors /100 words",
            "Sentences opening with a linker (pts)", "Sentence pairs in original order (pts)",
            "Less common words (pts)", "Mean word frequency (Zipf)", "Words", "Original words kept (%)"]
    lines = ["# Stress-test edits: did they change what we said? (manipulation check)", "",
             "Built by scripts/check_edits.py, before any stress-test scores were looked at. Each cell is the "
             "average change from the original essay (version minus original) over the essays; the last "
             "column is the share of the original's words still there, in order. Target measures for each "
             "edit are in **bold**. No AI judgment is used.", "",
             "| Edit | Dose | " + " | ".join(head) + " |", "|---|---|" + "---|" * len(head)]
    for r in g.itertuples():
        cells = []
        for c in cols:
            v = getattr(r, c)
            txt = f"{v:+.1f}" if c != "words_same" else f"{v:.0f}"
            if c == "word_frequency":
                txt = f"{v:+.2f}"
            if c in TARGETS.get(r.edit, []):
                txt = f"**{txt}**"
            cells.append(txt)
        lines.append(f"| {r.edit} | {r.dose} | " + " | ".join(cells) + " |")
    base = pd.DataFrame([measures(t, t) for t in orig])
    lines += ["", "Originals' own levels (average over the 200 essays), for scale: "
              + "; ".join(f"{h.split(' (')[0].lower()} {base[c].mean():.1f}" for h, c in zip(head, cols)
                          if c not in ("words_same", "order_kept")) + "."]
    lines += ["", VERDICT]
    (ROOT / "results" / "stress-edit-check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

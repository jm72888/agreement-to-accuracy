"""Step 6: build the stress-test essays (plan RQ3 and section 6b).

For each of the 200 stress-test originals (training essays scored 3 to 4) this makes:
  - 12 targeted edits: 4 skills x 3 doses (light, medium, heavy = about 10%, 30%, 60% of sentences)
      grammar      grammar errors put in (agreement, missing articles, plurals, "should to go")
      conventions  capitals, commas, apostrophes and end punctuation removed
      cohesion     sentence order shuffled inside paragraphs and opening linking words removed
      vocabulary   less common words swapped for plain, repeated ones ("beneficial" -> "good")
  - 3 controls that shouldn't change any score:
      names        the data's name placeholders (Generic_Name ...) swapped for ordinary names
                   (only essays that have a placeholder: 24 of 200)
      merged       all paragraphs joined into one block (essays with 2+ paragraphs)
      spacing      extra blank lines between paragraphs and two spaces after each sentence
  - the original itself.

The edits are plain Python rules (no AI writes them). Every version gets a random 12-character ID
that looks like an ELLIPSE ID, and the versions are shuffled, so nothing in a scoring request hints at
an edit. The key that links IDs to edits is kept in a separate file the models never see.

Writes:
  data/samples/stress.csv         what gets scored: random ID + text, in random order
  data/stress/stress-key.csv      ID -> original, edit, dose, sentences changed, change log
  results/stress-edits-report.md  how much each edit actually changed, with examples

Run (from the study folder):  python scripts/make_edits.py
"""
import json
import random
import re
from pathlib import Path

import pandas as pd

from scoring import load_texts

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEED = 20261210
DOSES = {"light": 0.10, "medium": 0.30, "heavy": 0.60}

# ---------------------------------------------------------------------------------------------
# Splitting text into paragraphs and sentences, keeping the exact original spacing
# ---------------------------------------------------------------------------------------------

def split_essay(text):
    """Returns (paragraphs, separators). Each paragraph is (sentences, gaps): the sentences and the
    exact whitespace between them, so join_essay(split_essay(t)) == t."""
    parts = re.split(r"(\n\s*)", text)
    paras, seps = [], []
    for i, part in enumerate(parts):
        if i % 2:
            seps.append(part)
        else:
            pieces = re.split(r"(?<=[.!?])(\s+)", part)
            paras.append([pieces[0::2], pieces[1::2]])
    return paras, seps


def join_essay(paras, seps):
    out = []
    for i, (sents, gaps) in enumerate(paras):
        p = "".join(s + (gaps[j] if j < len(gaps) else "") for j, s in enumerate(sents))
        out.append(p)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


def sentence_slots(paras):
    """Every real sentence as (paragraph number, sentence number)."""
    return [(pi, si) for pi, (sents, _) in enumerate(paras)
            for si, s in enumerate(sents) if re.search(r"[A-Za-z]", s)]


def keep_case(old, new):
    """Give the replacement the same first-letter case as the word it replaces."""
    if old[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


# ---------------------------------------------------------------------------------------------
# The four targeted edits. Each takes one sentence and returns (new sentence, what changed),
# or (sentence, None) if the rule can't apply to it.
# ---------------------------------------------------------------------------------------------

AGREE = {"is": "are", "are": "is", "was": "were", "were": "was", "has": "have", "have": "has",
         "does": "do", "do": "does", "isn't": "aren't", "aren't": "isn't", "wasn't": "weren't",
         "weren't": "wasn't", "doesn't": "don't", "don't": "doesn't"}
MODALS = r"(?:can|could|will|would|should|must|might)"


def grammar_rules(sent):
    """Candidate grammar errors for a sentence, as (description, new sentence)."""
    options = []
    for m in re.finditer(r"\b(" + "|".join(map(re.escape, AGREE)) + r")\b", sent, re.I):
        w = m.group(1)
        new = keep_case(w, AGREE[w.lower()])
        options.append((f"agreement: {w} -> {new}", sent[:m.start()] + new + sent[m.end():]))
    for m in re.finditer(r"(?<=[a-z,] )(the|a|an) (?=[a-z])", sent):
        options.append((f"article dropped: {m.group(1)}", sent[:m.start()] + sent[m.end():]))
    for m in re.finditer(r"\b(many|several|these|those|two|three|few|other|some) ([a-z]{3,}[^s\W])s\b", sent):
        options.append((f"plural: {m.group(2)}s -> {m.group(2)}",
                        sent[:m.start(2)] + m.group(2) + sent[m.end():]))
    for m in re.finditer(r"\b(" + MODALS + r") (?!not\b|be\b|have\b|to\b)([a-z]{2,})\b", sent, re.I):
        options.append((f"modal: {m.group(1)} {m.group(2)} -> {m.group(1)} to {m.group(2)}",
                        sent[:m.start(2)] + "to " + sent[m.start(2):]))
    return options


def edit_grammar(sent, rng):
    options = grammar_rules(sent)
    if not options:
        return sent, None
    what, new = rng.choice(options)
    return new, what


def edit_conventions(sent, rng):
    new = sent.lower()
    new = re.sub(r"[,;:\"'’“”]", "", new)
    new = re.sub(r"[.!?]+(\s*)$", r"\1", new)
    if new == sent:
        return sent, None
    return new, "lower case, punctuation removed"


LINKERS = ["in conclusion", "to conclude", "in summary", "to sum up", "on the other hand",
           "in the other hand", "for example", "for instance", "in addition", "as a result",
           "because of this", "because of that", "first of all", "in other words", "additionally",
           "furthermore", "moreover", "however", "therefore", "consequently", "thus", "hence",
           "also", "besides", "finally", "lastly", "firstly", "secondly", "thirdly", "first",
           "second", "third", "next", "then", "overall", "meanwhile", "instead", "otherwise",
           "nevertheless", "plus", "so", "but", "and"]
LINKER_RE = re.compile(r"^(\s*)(" + "|".join(map(re.escape, LINKERS)) + r")\b,?\s+", re.I)


def drop_linker(sent):
    m = LINKER_RE.match(sent)
    if not m or len(sent[m.end():].split()) < 3:
        return sent, None
    rest = sent[m.end():]
    return m.group(1) + rest[:1].upper() + rest[1:], f"linking word removed: {m.group(2)}"


# Plain words that stand in for less common ones. Kept to words of the same kind, so the sentence
# still reads as grammatical, and kept away from linking words so cohesion isn't touched.
SIMPLE = {
    "good": ["excellent", "wonderful", "amazing", "fantastic", "awesome", "positive", "helpful",
             "useful", "valuable", "effective", "beneficial", "productive", "successful",
             "advantageous", "favorable", "superb", "outstanding", "great", "perfect"],
    "bad": ["negative", "harmful", "terrible", "awful", "horrible", "detrimental", "dreadful",
            "unhealthy", "dangerous"],
    "hard": ["difficult", "challenging", "complicated", "stressful", "demanding", "tough"],
    "big": ["huge", "enormous", "massive", "tremendous", "significant", "major", "substantial",
            "considerable"],
    "many": ["numerous", "various", "multiple", "countless", "plenty of"],
    "very": ["extremely", "incredibly", "truly", "highly", "absolutely", "tremendously"],
    "a lot": ["significantly", "considerably", "substantially", "greatly"],
    "get": ["obtain", "acquire", "receive", "gain"],
    "gets": ["obtains", "acquires", "receives", "gains"],
    "got": ["obtained", "acquired", "received", "gained"],
    "help": ["assist", "assistance", "support"],
    "helps": ["assists", "supports"],
    "helped": ["assisted", "supported"],
    "helping": ["assisting", "supporting"],
    "show": ["demonstrate", "display", "reveal", "indicate"],
    "shows": ["demonstrates", "displays", "reveals", "indicates"],
    "use": ["utilize"],
    "uses": ["utilizes"],
    "used": ["utilized"],
    "think": ["believe"],
    "thinks": ["believes"],
    "thought": ["believed"],
    "make": ["create", "produce"],
    "makes": ["creates", "produces"],
    "made": ["created", "produced"],
    "making": ["creating", "producing"],
    "start": ["begin", "commence"],
    "starts": ["begins"],
    "started": ["began"],
    "need": ["require"],
    "needs": ["requires"],
    "needed": ["required"],
    "know": ["understand", "comprehend"],
    "knows": ["understands"],
    "people": ["individuals"],
    "chance": ["opportunity"],
    "chances": ["opportunities"],
    "happy": ["delighted", "pleased", "satisfied", "joyful", "glad"],
    "sad": ["depressed", "unhappy", "miserable"],
    "smart": ["intelligent", "clever", "brilliant"],
    "fast": ["quickly", "rapidly"],
    "now": ["currently", "nowadays"],
    "about": ["approximately", "regarding", "concerning"],
    "try": ["attempt"],
    "tried": ["attempted"],
    "picked": ["selected", "chose"],
    "keep": ["maintain"],
    "keeps": ["maintains"],
    "give": ["provide"],
    "gives": ["provides"],
    "because of": ["due to"],
    "a lot of": ["a great deal of", "a large amount of", "a variety of"],
    # Added after the first build (2026-12-10): mid-level words these students actually use. Words
    # whose swap could break the grammar ("take advantage of", "it benefits", "I prepared dinner",
    # "they are different") were left out, so the edit doesn't spill into grammar.
    "do": ["accomplish", "achieve"],
    "good things": ["advantages"],
    "pick": ["select", "choose"],
    "picks": ["selects", "chooses"],
    "picking": ["choosing"],
    "push": ["encourage", "motivate"],
    "pushes": ["encourages", "motivates"],
    "change": ["affect"],
    "changes": ["affects"],
    "thing": ["aspect", "factor", "element", "concept", "issue", "situation", "activity"],
    "things": ["aspects", "factors", "elements", "concepts", "issues", "situations", "activities"],
    "job": ["career", "occupation", "profession", "responsibility"],
    "jobs": ["careers", "occupations", "professions", "responsibilities"],
    "see": ["realize", "notice"],
    "saw": ["realized", "noticed"],
    "talk": ["communicate"],
    "talking": ["communicating"],
    "get ready": ["prepare"],
    "tell": ["explain"],
    "tells": ["explains"],
    "told": ["explained"],
    "go to": ["attend"],
    "going to": ["attending"],
    "went to": ["attended"],
    "maybe": ["probably", "perhaps"],
    "really": ["actually", "genuinely"],
    "some": ["several", "certain amount of"],
    "nice": ["beautiful", "pleasant", "lovely"],
    "do well": ["succeed"],
}
VOCAB = {hard.lower(): plain for plain, hards in SIMPLE.items() for hard in hards}
VOCAB_RE = re.compile(r"\b(" + "|".join(sorted(map(re.escape, VOCAB), key=len, reverse=True)) + r")\b", re.I)


def edit_vocabulary(sent, rng):
    changes = []

    def swap(m):
        plain = keep_case(m.group(1), VOCAB[m.group(1).lower()])
        changes.append(f"{m.group(1)} -> {plain}")
        return plain

    new = VOCAB_RE.sub(swap, sent)
    return (new, "; ".join(changes)) if changes else (sent, None)


SENTENCE_EDITS = {"grammar": edit_grammar, "conventions": edit_conventions,
                  "vocabulary": edit_vocabulary}


def apply_sentence_edit(text, edit, share, rng):
    """Edit about `share` of the sentences. Sentences the rule can't change are skipped and another
    one is tried, so the share is met whenever enough sentences qualify."""
    paras, seps = split_essay(text)
    slots = sentence_slots(paras)
    target = max(1, round(share * len(slots)))
    order = slots[:]
    rng.shuffle(order)
    log = []
    for pi, si in order:
        if len(log) == target:
            break
        new, what = SENTENCE_EDITS[edit](paras[pi][0][si], rng)
        if what:
            paras[pi][0][si] = new
            log.append({"paragraph": pi, "sentence": si, "change": what})
    return join_essay(paras, seps), log, len(slots), target


def apply_cohesion(text, share, rng):
    """Shuffle the order of the chosen sentences inside their paragraphs and remove linking words
    that open them. A chosen sentence alone in its paragraph swaps with a neighbour."""
    paras, seps = split_essay(text)
    slots = sentence_slots(paras)
    target = max(1, round(share * len(slots)))
    movable = [s for s in slots if len(sentence_slots([paras[s[0]]])) >= 2]
    order = movable[:]
    rng.shuffle(order)
    chosen = sorted(order[:target])
    log = []
    by_para = {}
    for pi, si in chosen:
        by_para.setdefault(pi, []).append(si)
    for pi, idxs in by_para.items():
        sents = paras[pi][0]
        real = [i for i in range(len(sents)) if re.search(r"[A-Za-z]", sents[i])]
        if len(idxs) == 1:
            others = [i for i in real if i != idxs[0]]
            idxs = sorted(idxs + [rng.choice(others)])
        new_order = idxs[:]
        while new_order == idxs:
            rng.shuffle(new_order)
        moved = [sents[i] for i in new_order]
        for dest, s in zip(idxs, moved):
            sents[dest] = s
        log.append({"paragraph": pi, "change": f"sentences {idxs} reordered as {new_order}"})
    for pi, si in chosen:
        new, what = drop_linker(paras[pi][0][si])
        if what:
            paras[pi][0][si] = new
            log.append({"paragraph": pi, "sentence": si, "change": what})
    affected = len({(pi, si) for pi, si in chosen})
    return join_essay(paras, seps), log, len(slots), affected


# ---------------------------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------------------------

# Ordinary first names that suggest a range of backgrounds; one is picked per essay and recorded.
FIRST_NAMES = ["Emily", "Jake", "Maria", "Carlos", "Jamal", "Aaliyah", "Wei", "Mei", "Priya",
               "Arjun", "Ahmed", "Fatima", "Nguyen", "Olga", "Kofi", "Sofia"]
SURNAMES = ["Smith", "Garcia", "Johnson", "Chen", "Patel", "Hassan", "Nguyen", "Kim"]
PLACEHOLDER = re.compile(r"\b(Generic_Name|Generic_City|Generic_School|Generic_school|TEACHER_NAME|"
                         r"STUDENT_NAME|PROPER_NAME|LOCATION_NAME|Generic_\w+)\b")


def control_names(text, rng):
    if not PLACEHOLDER.search(text):
        return None, None
    first = rng.choice(FIRST_NAMES)
    swaps = {"Generic_Name": first, "STUDENT_NAME": first, "PROPER_NAME": first,
             "TEACHER_NAME": f"Mr. {rng.choice(SURNAMES)}", "Generic_City": "Springfield",
             "LOCATION_NAME": "Springfield", "Generic_School": "Lincoln High School",
             "Generic_school": "Lincoln High School"}
    used = sorted(set(PLACEHOLDER.findall(text)))
    new = PLACEHOLDER.sub(lambda m: swaps.get(m.group(1), "Springfield"), text)
    return new, [{"change": f"{u} -> {swaps.get(u, 'Springfield')}"} for u in used]


def control_merged(text, rng):
    paras = [p.strip() for p in re.split(r"\n\s*", text) if p.strip()]
    if len(paras) < 2:
        return None, None
    return " ".join(paras), [{"change": f"{len(paras)} paragraphs merged into 1"}]


def control_spacing(text, rng):
    new = re.sub(r"\n\s*", "\n\n\n", text.strip())
    new = re.sub(r"(?<=[.!?]) (?=\S)", "  ", new)
    return new, [{"change": "blank lines between paragraphs doubled; two spaces after sentences"}]


CONTROLS = {"names": control_names, "merged": control_merged, "spacing": control_spacing}


# ---------------------------------------------------------------------------------------------

def random_id(rng, used):
    while True:
        i = "".join(rng.choice("0123456789ABCDEF") for _ in range(12))
        if i not in used:
            used.add(i)
            return i


def main():
    rng = random.Random(SEED)
    texts = load_texts()
    originals = pd.read_csv(DATA / "samples" / "stress_originals.csv", dtype={"text_id_kaggle": str})
    rows, used = [], set(texts)
    for _, o in originals.iterrows():
        text = texts[o.text_id_kaggle]
        paras, seps = split_essay(text)
        assert join_essay(paras, seps) == text, f"split/join changed {o.text_id_kaggle}"
        base = {"original_id": o.text_id_kaggle, "prompt": o.prompt, "Overall": o.Overall,
                "in_core": o.in_core}
        versions = [("original", "none", text, [], len(sentence_slots(paras)), 0)]
        for edit in ["grammar", "conventions", "cohesion", "vocabulary"]:
            for dose, share in DOSES.items():
                if edit == "cohesion":
                    new, log, n, changed = apply_cohesion(text, share, rng)
                else:
                    new, log, n, _ = apply_sentence_edit(text, edit, share, rng)
                    changed = len(log)
                versions.append((edit, dose, new, log, n, changed))
        for name, fn in CONTROLS.items():
            new, log = fn(text, rng)
            if new is not None:
                versions.append((name, "control", new, log, len(sentence_slots(paras)), 0))
        for edit, dose, new, log, n, changed in versions:
            rows.append({**base, "item_id": random_id(rng, used), "edit": edit, "dose": dose,
                         "sentences": n, "sentences_changed": changed,
                         "share_changed": round(changed / n, 3) if n else 0,
                         "identical_to_original": new == text, "changes": json.dumps(log),
                         "text": new})
    df = pd.DataFrame(rows)
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)
    # An edit that couldn't change anything (no sentence qualified) isn't scored: it's the original.
    df["scored"] = (df.edit == "original") | ~df.identical_to_original

    (DATA / "stress").mkdir(exist_ok=True)
    df[df.scored][["item_id", "text"]].rename(columns={"item_id": "text_id_kaggle"}).to_csv(
        DATA / "samples" / "stress.csv", index=False)
    key = df.drop(columns=["text"])
    key["in_core"] = key.in_core.astype(str).str.lower() == "true"
    key.to_csv(DATA / "stress" / "stress-key.csv", index=False)
    df.to_csv(DATA / "stress" / "stress-versions-with-text.csv", index=False)
    write_report(df)
    print(f"{df.scored.sum()} versions of {originals.shape[0]} essays written to data/samples/stress.csv")


def write_report(df):
    ed = df[df.edit != "original"]
    lines = ["# Stress-test edits: what each edit actually changed", "",
             "Built by scripts/make_edits.py. Target share of sentences: light 10%, medium 30%, heavy "
             "60%. 'Reached target' = essays where enough sentences qualified for the rule.", "",
             "| Edit | Dose | Essays | Mean share of sentences changed | Reached target | Identical to original |",
             "|---|---|---|---|---|---|"]
    order = {e: i for i, e in enumerate(["grammar", "conventions", "cohesion", "vocabulary", "names",
                                         "merged", "spacing"])}
    ed = ed.assign(_o=ed.edit.map(order), _d=ed.dose.map({"light": 0, "medium": 1, "heavy": 2,
                                                          "control": 3}))
    for (_, _, edit, dose), g in ed.groupby(["_o", "_d", "edit", "dose"]):
        target = DOSES.get(dose)
        reached = "" if target is None else \
            f"{(g.sentences_changed >= (g.sentences * target).round().clip(lower=1)).mean():.0%}"
        lines.append(f"| {edit} | {dose} | {len(g)} | {g.share_changed.mean():.0%} | {reached} | "
                     f"{g.identical_to_original.sum()} |")
    lines += ["", f"Versions to score: {df.scored.sum()} of {len(df)} built (versions identical to their "
              "original are not scored).", "",
              "## Examples (first changed sentence of one essay per edit, heavy dose)", ""]
    ex = df[df.dose == "heavy"].groupby("edit").head(1)
    for _, r in ex.iterrows():
        log = json.loads(r.changes)[:4]
        lines.append(f"- **{r.edit}:** " + "; ".join(c["change"] for c in log))
    (ROOT / "results" / "stress-edits-report.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

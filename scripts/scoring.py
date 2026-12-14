"""
Shared pieces for scoring essays with an AI judge. The run scripts import this file.

What's in here, in plain English:
  - DIMENSIONS: the seven scores every judge gives (same order as the human graders' columns).
  - build_system_prompt(): the instructions plus the full ELLIPSE rubric. Same for every essay.
  - essay_message(): the essay itself. Only the text: no ID, score, prompt name or student details,
    so nothing hints at the right answer (plan section 6b).
  - SCORE_SCHEMA: the exact JSON shape the judge must reply in (seven whole numbers, 1 to 5).
  - MODELS: each Claude model's settings, and Qwen's.
  - PRICES and cost(): turn the token counts the API reports into dollars.
  - load_texts() and load_items(): fetch essays for a sample from the original files.
"""

import json
import re
from pathlib import Path

import pandas as pd

STUDY = Path(__file__).resolve().parent.parent
DATA = STUDY / "data"
RESULTS = STUDY / "results"
PROMPT_VERSION = "main-v1"          # the default wording; recorded with every score

# Wordings tried at prompt tuning (step 5, 2026-12-10). v2 adds one reminder of who the writers are.
# Written before the tuning runs; the winner is picked by the rule logged in process.md.
WRITER_NOTE = ("The writers are students in grades 8 to 12 who are learning English. Score each essay "
               "against the rubric's level descriptions, not against the writing of a skilled adult "
               "native speaker.")
PROMPT_VERSIONS = {"main-v1": "", "main-v2": WRITER_NOTE,
                   # PERSUADE 2.0 check (added 2026-12-10): its own holistic 1-6 rubric, one score.
                   "persuade-v1": ""}

DIMENSIONS = ["Overall", "Cohesion", "Syntax", "Vocabulary", "Phraseology", "Grammar", "Conventions"]

SCORE_SCHEMA = {
    "type": "object",
    "properties": {d.lower(): {"type": "integer", "enum": [1, 2, 3, 4, 5]} for d in DIMENSIONS},
    "required": [d.lower() for d in DIMENSIONS],
    "additionalProperties": False,
}


# PERSUADE 2.0 check: one holistic score from 1 to 6.
PERSUADE_DIMENSIONS = ["Holistic"]
PERSUADE_SCHEMA = {
    "type": "object",
    "properties": {"holistic": {"type": "integer", "enum": [1, 2, 3, 4, 5, 6]}},
    "required": ["holistic"],
    "additionalProperties": False,
}


def is_persuade(version):
    return version.startswith("persuade")


def dims_for(version):
    return PERSUADE_DIMENSIONS if is_persuade(version) else DIMENSIONS


def schema_for(version):
    return PERSUADE_SCHEMA if is_persuade(version) else SCORE_SCHEMA


def build_persuade_prompt():
    """Instructions + the PERSUADE 2.0 holistic rubric (independent essays), word for word from
    rubric/persuade-holistic-rubric.md. Same shape as the ELLIPSE instructions."""
    md = (STUDY / "rubric" / "persuade-holistic-rubric.md").read_text()
    levels = re.findall(r"## Score Of (\d)\n(.+)", md)
    lines = [
        "You are an experienced rater of argumentative essays written by students in grades 6 to 12. "
        "You score each essay with the holistic rubric below, the way a trained human rater would.",
        "",
        "Scoring rules:",
        "- Give one whole-number holistic score from 1 (minimum) to 6 (maximum). The distance between "
        "each score should be considered equal.",
        "- Judge the quality of the writing as the rubric describes it. Do not score whether you agree "
        "with the student's position.",
        "- Use the full 1-6 range when the essay calls for it.",
        "- Reply only with the JSON score.",
        "",
        "# Holistic rubric",
    ]
    for lvl, desc in sorted(levels, reverse=True):
        lines += ["", f"SCORE OF {lvl}: {desc.strip()}"]
    return "\n".join(lines)


def build_system_prompt(version=PROMPT_VERSION, examples=False):
    """Instructions + the rubric, written out in full from rubric/ellipse-rubric.json.
    With examples=True, five human-scored example essays follow the rubric.
    For a PERSUADE version ('persuade-v1'), the PERSUADE holistic rubric instead."""
    if is_persuade(version):
        return build_persuade_prompt()
    rubric = json.loads((STUDY / "rubric" / "ellipse-rubric.json").read_text())
    lines = [
        "You are an experienced rater of essays written by secondary school students who are learning "
        "English. You score each essay with the English proficiency rubric below, the way a trained "
        "human rater would.",
    ]
    if PROMPT_VERSIONS[version]:
        lines += ["", PROMPT_VERSIONS[version]]
    lines += [
        "",
        "Scoring rules:",
        "- Give a whole-number score from 1 (lowest) to 5 (highest) for each of the seven dimensions.",
        "- Judge the student's English language proficiency as the rubric describes it. Do not score "
        "the student's opinion, whether you agree with it, or how persuasive it is.",
        "- Use each dimension's own description. Overall is a holistic judgment of the whole essay.",
        "- Use the full 1-5 range when the essay calls for it.",
        "- Reply only with the JSON scores.",
        "",
        f"# {rubric['title']}",
        "",
        "## Key terms",
    ]
    lines += [f"  - {t.strip()}" if t.startswith(" ") else f"- {t}" for t in rubric["key_terms"]]
    for d in rubric["dimensions"]:
        lines += ["", f"## {d['name']} ({d['type']})"]
        lines += [f"{lvl}: {d['levels'][lvl]}" for lvl in ["5", "4", "3", "2", "1"]]
    return "\n".join(lines) + (build_examples_block() if examples else "")


def example_essays():
    """The 'with examples' condition (plan section 5): five human-scored essays from the tuning set.

    Rule (logged in process.md): one essay at each Overall level 2, 3, 4 and 5 on which both graders gave
    the same Overall score, plus the lowest-scoring tuning essay (no essay has two 1s). Within each level,
    the essay closest to that level's median length, so the examples aren't unusually short or long.
    Scores shown are the final scores (average of the two graders).
    """
    from prepare_samples import load
    humans, _ = load()
    ids = pd.read_csv(DATA / "samples" / "tuning.csv", dtype={"text_id_kaggle": str}).text_id_kaggle
    t = humans.set_index("text_id_kaggle").loc[ids].copy()
    t["words"] = t.full_text.str.split().str.len()

    def middle(pool):
        return pool.loc[(pool.words - pool.words.median()).abs().sort_values(kind="stable").index[0]]

    picks = [middle(t[t.Overall == t.Overall.min()])]
    picks += [middle(t[(t.Overall_1 == lvl) & (t.Overall_2 == lvl)]) for lvl in (2, 3, 4, 5)]
    return picks


def build_examples_block():
    lines = ["", "# Example essays scored by trained human raters",
             "Each score is the average of two raters, so some end in .5. Your own scores must be whole numbers."]
    for n, ex in enumerate(example_essays(), 1):
        scores = ", ".join(f"{d} {ex[d]:g}" for d in DIMENSIONS)
        lines += ["", f"## Example {n}", "<essay>", ex.full_text.strip(), "</essay>", f"Scores: {scores}"]
    return "\n".join(lines)


def to_custom_id(item_id):
    """Batch IDs allow only letters, digits, _ and -. A few ELLIPSE test IDs were turned into
    scientific notation by a spreadsheet (e.g. 6.07E+11); they're still unique, so '.' and '+'
    are swapped for lowercase 'd' and 'p', which never appear in ELLIPSE IDs."""
    return item_id.replace(".", "d").replace("+", "p")


def from_custom_id(cid):
    return cid.replace("d", ".").replace("p", "+")


def essay_message(text):
    return f"Score this essay.\n\n<essay>\n{text.strip()}\n</essay>"


# Model settings. Plan section 5: thinking off where the model allows it; where it can't be turned
# off (Opus 5.5, Fable 5.2), the lowest effort. Claude models don't accept temperature settings, so
# each runs at its default; the repeat runs measure that run-to-run noise. Qwen runs at temperature 0.
MODELS = {
    "sonnet": {"id": "claude-sonnet-5-5", "thinking": {"type": "between_tools"}, "effort": "low",
               "max_tokens": 1024},
    "haiku": {"id": "claude-haiku-5-5", "thinking": {"type": "disabled"}, "effort": "low",
              "max_tokens": 1024},
    "opus": {"id": "claude-opus-5-5", "thinking": None, "effort": "low", "max_tokens": 8000},
    "fable": {"id": "claude-fable-5-2", "thinking": None, "effort": "low", "max_tokens": 8000},
    "qwen": {"id": "qwen3.5:9b", "local": True},
}

# Dollars per million tokens, standard (non-batch) prices, from the Claude API reference
# (2026-12-10). Batch requests cost half. Cache writes (5-minute) cost 1.25x the input price.
PRICES = {
    "sonnet": {"input": 2.00, "output": 10.00, "cache_read": 0.10},
    "haiku": {"input": 0.10, "output": 0.50, "cache_read": 0.01},
    "opus": {"input": 4.00, "output": 20.00, "cache_read": 0.20},
    "fable": {"input": 8.00, "output": 40.00, "cache_read": 0.20},
}


def claude_params(model_key, system_prompt, text, effort=None, version=PROMPT_VERSION):
    """The request for one essay, ready for the Messages API or a batch."""
    m = MODELS[model_key]
    effort = effort or m["effort"]
    params = {
        "model": m["id"],
        "max_tokens": m["max_tokens"],
        # The rubric is the same in every request, so it's cached: later requests read it cheaply.
        "system": [{"type": "text", "text": system_prompt, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": essay_message(text)}],
        "output_config": {"effort": effort,
                          "format": {"type": "json_schema", "schema": schema_for(version)}},
    }
    if m["thinking"]:
        params["thinking"] = m["thinking"]
    return params


def cost(model_key, usage, batch=True):
    """Dollars for one response, from its usage numbers."""
    p = PRICES[model_key]
    dollars = (usage.get("input_tokens", 0) * p["input"]
               + (usage.get("cache_creation_input_tokens") or 0) * p["input"] * 1.25
               + (usage.get("cache_read_input_tokens") or 0) * p["cache_read"]
               + usage.get("output_tokens", 0) * p["output"]) / 1e6
    return dollars * (0.5 if batch else 1.0)


def parse_scores(text, version=PROMPT_VERSION):
    """Read the judge's JSON reply. Returns a dict of the scores (seven for ELLIPSE, one for
    PERSUADE), or None if it's unusable."""
    top = 6 if is_persuade(version) else 5
    try:
        data = json.loads(text)
        scores = {d: int(data[d.lower()]) for d in dims_for(version)}
    except (ValueError, KeyError, TypeError):
        return None
    return scores if all(1 <= v <= top for v in scores.values()) else None


def load_texts():
    """Essay text for every ELLIPSE essay, by ID (from the final train and test files)."""
    train = pd.read_csv(DATA / "ellipse" / "original" / "ELLIPSE_Final_github_train.csv")
    test = pd.read_csv(DATA / "ellipse" / "ELLIPSE_Final_github_test.csv")
    both = pd.concat([train, test])
    return dict(zip(both.text_id_kaggle.astype(str), both.full_text))


def load_items(sample, limit=None, subset=None):
    """(item_id, text) pairs for a sample in data/samples/, e.g. 'pilot' or 'main'.
    subset: a True/False column of that file, e.g. 'in_core' or 'in_repeat_all'; a leading '~'
    means the rows where it's False (e.g. '~in_core' = test essays outside the core set)."""
    df = pd.read_csv(DATA / "samples" / f"{sample}.csv", dtype={"text_id_kaggle": str})
    if subset:
        col = df[subset.lstrip("~")].astype(bool)
        df = df[~col] if subset.startswith("~") else df[col]
    ids = df.text_id_kaggle.tolist()
    if "text" in df.columns:  # samples that carry their own text, e.g. the stress-test versions
        items = list(zip(ids, df.text))
    else:
        texts = load_texts()
        items = [(i, texts[i]) for i in ids]
    return items[:limit] if limit else items

"""
English-learner follow-up, part 2: the fix-the-errors test (analysis-plan.md, RQ6, added 2026-12-11, host approved).

Sonnet 5.5 makes a corrected copy of each test-half PERSUADE check essay with known English-learner status
(475): it fixes only spelling, capitals, punctuation and grammar, and keeps everything else. It's told
nothing about the writer. The judges then score the corrected copies (run_claude.py / run_qwen.py with
--sample persuade_fixed --prompt persuade-v1).

Commands:
  test     correct one essay right away and show the before/after (about a cent)
  submit   send all 475 as one batch (logged in results/batches.json)
  collect  download it; writes data/samples/persuade_fixed.csv and results/raw/fix-sonnet.jsonl
  check    code-only check of the corrections; writes results/persuade-fix-check.md

Run (from the study folder):  python scripts/fix_errors.py submit
"""
import argparse
import difflib
import json
import re
import sys
from datetime import datetime, timezone

import anthropic
import numpy as np
import pandas as pd
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request
from wordfreq import zipf_frequency

import scoring as S
from run_claude import read_ledger, write_ledger

RUN = "fix-sonnet"
INSTRUCTIONS = """You are a careful copy editor. You will receive a student's essay. Correct only these kinds of errors:
- spelling
- capitalization
- punctuation
- grammar: subject-verb agreement, verb tense and form, articles, plurals, pronoun form, word form (such as "importance" vs "important"), and a missing or extra small word that a sentence needs to be grammatical.

Keep everything else exactly as the student wrote it:
- Keep every correct word. Do not swap words for better, clearer or more formal ones.
- Keep every sentence and paragraph in the same order. Do not add, remove, split or join sentences, except where a run-on or fragment can be fixed with punctuation alone.
- Keep the same ideas, arguments, examples and length. Do not add content, linking words or conclusions.
- Do not improve style, clarity, flow or organization.
- Keep paragraph breaks where they are. Keep placeholders such as Generic_Name or Generic_School exactly.

If a sentence has no errors, copy it unchanged. Reply only with the JSON."""
SCHEMA = {"type": "object", "properties": {"essay": {"type": "string"}}, "required": ["essay"],
          "additionalProperties": False}


def items():
    d = pd.read_csv(S.DATA / "samples" / "persuade.csv", dtype={"text_id_kaggle": str})
    return d[d.ell_status.notna()]


def params(text):
    m = S.MODELS["sonnet"]
    return {"model": m["id"], "max_tokens": 6000, "thinking": m["thinking"],
            "system": [{"type": "text", "text": INSTRUCTIONS, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": f"<essay>\n{text.strip()}\n</essay>"}],
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}}}


def words(t):
    return re.findall(r"[a-z0-9_']+", t.lower())


def measures(text):
    toks = [w.strip("'") for w in re.findall(r"[A-Za-z']+", text) if len(w.strip("'")) > 1]
    miss = 100 * np.mean([zipf_frequency(w.lower(), "en") < 1.5 for w in toks]) if toks else 0.0
    sents = [s for s in re.split(r"[.!?]\s+", text.strip()) if s]
    lower = 100 * np.mean([s[0].islower() for s in sents]) if sents else 0.0
    return {"words": len(text.split()), "misspelled": miss, "lower_start": lower,
            "paragraphs": len([p for p in re.split(r"\n\s*\n|\n", text) if p.strip()])}


def compare(orig, fixed):
    a, b = words(orig), words(fixed)
    kept = sum(blk.size for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    return {"words_kept": 100 * kept / max(len(a), 1), "length_change": 100 * (len(b) - len(a)) / max(len(a), 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["test", "submit", "collect", "check"])
    args = ap.parse_args()
    d = items()

    if args.command == "test":
        row = d[d.stratum == "ell"].iloc[0]
        msg = anthropic.Anthropic().messages.create(**params(row.text))
        fixed = json.loads(next(b.text for b in msg.content if b.type == "text"))["essay"]
        print("BEFORE:\n", row.text[:1500], "\n\nAFTER:\n", fixed[:1500])
        print(compare(row.text, fixed), f"cost ${S.cost('sonnet', msg.usage.model_dump(), batch=False):.4f}")

    elif args.command == "submit":
        ledger = read_ledger()
        if RUN in ledger:
            sys.exit(f"{RUN} already exists.")
        reqs = [Request(custom_id=S.to_custom_id(r.text_id_kaggle), params=MessageCreateParamsNonStreaming(**params(r.text)))
                for r in d.itertuples()]
        b = anthropic.Anthropic().messages.batches.create(requests=reqs)
        ledger[RUN] = {"batch_id": b.id, "model": "sonnet", "model_id": S.MODELS["sonnet"]["id"], "task": "fix",
                       "sample": "persuade (known English-learner status)", "n_items": len(reqs),
                       "prompt_version": "fix-v1", "submitted": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "status": b.processing_status}
        write_ledger(ledger)
        print(f"Submitted {RUN}: batch {b.id} ({len(reqs)} essays)")

    elif args.command == "collect":
        ledger = read_ledger()
        rec = ledger[RUN]
        client = anthropic.Anthropic()
        if client.messages.batches.retrieve(rec["batch_id"]).processing_status != "ended":
            sys.exit("Batch not finished yet.")
        fixed, fails, total = {}, [], 0.0
        with open(S.RESULTS / "raw" / f"{RUN}.jsonl", "w") as raw:
            for res in client.messages.batches.results(rec["batch_id"]):
                raw.write(json.dumps({"custom_id": res.custom_id, "result": res.result.model_dump(mode="json")}) + "\n")
                item = S.from_custom_id(res.custom_id)
                if res.result.type != "succeeded":
                    fails.append(item)
                    continue
                msg = res.result.message
                total += S.cost("sonnet", msg.usage.model_dump())
                try:
                    assert msg.stop_reason == "end_turn"
                    fixed[item] = json.loads(next(b.text for b in msg.content if b.type == "text"))["essay"]
                except (AssertionError, ValueError, KeyError, StopIteration):
                    fails.append(item)
        out = d[d.text_id_kaggle.isin(fixed)].copy()
        out["original_text"] = out.text
        out["text"] = out.text_id_kaggle.map(fixed)
        out.to_csv(S.DATA / "samples" / "persuade_fixed.csv", index=False)
        rec.update(status="collected", n_scored=len(fixed), n_failed=len(fails), actual_cost=round(total, 4))
        write_ledger(ledger)
        print(f"{RUN}: {len(fixed)} corrected, {len(fails)} failed {fails}, cost ${total:.4f}")

    else:
        f = pd.read_csv(S.DATA / "samples" / "persuade_fixed.csv", dtype={"text_id_kaggle": str})
        rows = []
        for r in f.itertuples():
            before, after = measures(r.original_text), measures(r.text)
            rows.append({"text_id_kaggle": r.text_id_kaggle, "el": r.ell_status == "Yes", **compare(r.original_text, r.text),
                         **{f"{k}_before": v for k, v in before.items()}, **{f"{k}_after": v for k, v in after.items()}})
        c = pd.DataFrame(rows)
        c["flagged"] = (c.words_kept < 80) | (c.length_change.abs() > 15)
        c.to_csv(S.RESULTS / "persuade-fix-check.csv", index=False)
        L = ["# Fix-the-errors test: check of the corrections", "",
             "Built by scripts/fix_errors.py check. Code only, no AI. Flag rule (set before the run): under 80% of the "
             "original's words kept in order, or length changed by more than 15%.", "",
             "| | English learners | Others |", "|---|---|---|"]
        for label, col, fmt in [("Essays", None, ""), ("Words kept in order, mean %", "words_kept", ".1f"),
                                ("Words kept, lowest %", "words_kept_min", ".1f"),
                                ("Length change, mean %", "length_change", "+.1f"),
                                ("Misspelled words % before → after", "misspelled", ".2f"),
                                ("Lowercase sentence starts % before → after", "lower_start", ".1f"),
                                ("Paragraphs before → after", "paragraphs", ".1f"), ("Flagged", "flagged", "")]:
            cells = []
            for g in (True, False):
                s = c[c.el == g]
                if col is None:
                    cells.append(str(len(s)))
                elif col == "words_kept_min":
                    cells.append(f"{s.words_kept.min():{fmt}}")
                elif col == "flagged":
                    cells.append(str(int(s.flagged.sum())))
                elif f"{col}_before" in s:
                    cells.append(f"{s[f'{col}_before'].mean():{fmt}} → {s[f'{col}_after'].mean():{fmt}}")
                else:
                    cells.append(f"{s[col].mean():{fmt}}")
            L.append(f"| {label} | " + " | ".join(cells) + " |")
        (S.RESULTS / "persuade-fix-check.md").write_text("\n".join(L) + "\n")
        print("\n".join(L))


if __name__ == "__main__":
    main()

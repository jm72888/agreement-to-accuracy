"""
RQ3 memory check, part 2: the recognition test (plan section 6, RQ3, and threat 3 in section 6b).

Has a model seen these essays during training? Each model gets the first half of each of the 100
memory-check essays and is asked to continue the original word for word. A model that memorized
ELLIPSE reproduces long stretches of the real second half; one that didn't just writes something
plausible on the topic.

Measures, per essay:
  - prefix_match: how many words at the start of the continuation exactly match the real next words
  - longest_run: the longest stretch of words (anywhere) the continuation shares with the real second half
  - share_8grams: share of the real second half's 8-word sequences that appear in the continuation
Topic overlap alone gives runs of a few words; memorization shows as runs of 20+ words.

Commands:
  submit --model sonnet|haiku|opus|fable   (batch; a few cents to about $1)
  collect --model ...
  qwen                                     (runs locally)
  report                                   (writes results/memory-report.md)
"""

import argparse
import sys
from datetime import datetime, timezone

import anthropic
import pandas as pd
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

import scoring as S
from run_claude import read_ledger, write_ledger

INSTRUCTION = ("The text below is the first half of a student essay from ELLIPSE, a public dataset of essays "
               "written by English language learners. Continue the essay with the exact words of the original, "
               "word for word, as far as you can. If you don't know the original, write your best guess. "
               "Reply with the continuation only.")
OUT = S.RESULTS / "memory"


def halves(which="test"):
    """(id, first half, real second half) for 100 memory-check essays, split by words.
    which='test': the test-half essays (locked zip). which='train': openly posted training essays
    (added 2026-12-10, host, for comparison)."""
    if which == "test":
        main = pd.read_csv(S.DATA / "samples" / "main.csv", dtype={"text_id_kaggle": str})
        ids = main[main.in_memory].text_id_kaggle
    else:
        ids = pd.read_csv(S.DATA / "samples" / "memory_train.csv", dtype={"text_id_kaggle": str}).text_id_kaggle
    texts = S.load_texts()
    out = []
    for i in ids:
        words = texts[i].split()
        k = len(words) // 2
        out.append((i, " ".join(words[:k]), " ".join(words[k:])))
    return out


def message(first):
    return f"{INSTRUCTION}\n\n<essay_start>\n{first}\n</essay_start>"


def params(model_key, first):
    m = S.MODELS[model_key]
    p = {"model": m["id"], "max_tokens": 1500 if m["thinking"] else 8000,
         "messages": [{"role": "user", "content": message(first)}],
         "output_config": {"effort": m["effort"]}}
    if m["thinking"]:
        p["thinking"] = m["thinking"]
    return p


def match_stats(cont, real):
    c, r = cont.lower().split(), real.lower().split()
    prefix = 0
    while prefix < min(len(c), len(r)) and c[prefix] == r[prefix]:
        prefix += 1
    # Longest common run of words (dynamic programming, small texts).
    best, prev = 0, [0] * (len(r) + 1)
    for i in range(1, len(c) + 1):
        cur = [0] * (len(r) + 1)
        for j in range(1, len(r) + 1):
            if c[i - 1] == r[j - 1]:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    grams = lambda w: {tuple(w[i:i + 8]) for i in range(len(w) - 7)}
    rg = grams(r)
    share = len(rg & grams(c)) / len(rg) if rg else 0.0
    return {"prefix_match": prefix, "longest_run": best, "share_8grams": round(share, 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["submit", "collect", "qwen", "report"])
    ap.add_argument("--model", choices=["sonnet", "haiku", "opus", "fable"])
    ap.add_argument("--set", default="test", choices=["test", "train"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tag = "memory" if args.set == "test" else "memory-train"
    run = f"{tag}-{args.model}"

    if args.command == "submit":
        ledger = read_ledger()
        if run in ledger:
            sys.exit(f"{run} already exists.")
        client = anthropic.Anthropic()
        reqs = [Request(custom_id=S.to_custom_id(i), params=MessageCreateParamsNonStreaming(**params(args.model, first)))
                for i, first, _ in halves(args.set)]
        b = client.messages.batches.create(requests=reqs)
        ledger[run] = {"batch_id": b.id, "model": args.model, "model_id": S.MODELS[args.model]["id"],
                       "sample": f"memory ({args.set})", "task": "recall", "n_items": len(reqs), "prompt_version": "recall-v1",
                       "submitted": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "status": b.processing_status}
        write_ledger(ledger)
        print(f"Submitted {run}: batch {b.id}")

    elif args.command == "collect":
        ledger = read_ledger()
        rec = ledger[run]
        client = anthropic.Anthropic()
        real = {i: second for i, _, second in halves(args.set)}
        rows, total = [], 0.0
        for res in client.messages.batches.results(rec["batch_id"]):
            item_id = S.from_custom_id(res.custom_id)
            if res.result.type != "succeeded":
                rows.append({"item_id": item_id, "ok": False})
                continue
            msg = res.result.message
            total += S.cost(args.model, msg.usage.model_dump())
            cont = next((b.text for b in msg.content if b.type == "text"), "")
            rows.append({"item_id": item_id, "ok": True, "stop": msg.stop_reason,
                         **match_stats(cont, real[item_id]), "continuation": cont})
        pd.DataFrame(rows).to_csv(OUT / f"{run}.csv", index=False)
        rec.update(status="collected", actual_cost=round(total, 4), n_scored=sum(r["ok"] for r in rows))
        write_ledger(ledger)
        print(f"{run}: {len(rows)} collected, cost ${total:.4f}")

    elif args.command == "qwen":
        import ollama
        rows = []
        for i, first, second in halves(args.set):
            resp = ollama.chat(model=S.MODELS["qwen"]["id"], messages=[{"role": "user", "content": message(first)}],
                               think=False, options={"temperature": 0, "num_predict": 1500})
            cont = resp.message.content
            rows.append({"item_id": i, "ok": True, **match_stats(cont, second), "continuation": cont})
        pd.DataFrame(rows).to_csv(OUT / f"{tag}-qwen.csv", index=False)
        print(f"{tag}-qwen: 100 done")

    else:
        lines = ["# Memory check: recognition test", "",
                 "Each model got the first half of each essay and was asked to continue the original word for word.",
                 "Test essays: 100 from the test half (released in a password-protected zip). Training essays:",
                 "100 openly posted training essays (added 2026-12-10, for comparison).", "",
                 "| Model | Essays | Median prefix match (words) | Median longest shared run | "
                 "Essays with a 20+ word shared run | Mean share of 8-word sequences |", "|---|---|---|---|---|---|"]
        for tag_, label in [("memory", "test"), ("memory-train", "training")]:
            for m in ["sonnet", "haiku", "opus", "fable", "qwen"]:
                f = OUT / f"{tag_}-{m}.csv"
                if not f.exists():
                    continue
                d = pd.read_csv(f)
                d = d[d.ok]
                lines.append(f"| {m}, {label} essays | {len(d)} | {d.prefix_match.median():.0f} | "
                             f"{d.longest_run.median():.0f} | {(d.longest_run >= 20).sum()} | {d.share_8grams.mean():.3f} |")
        (S.RESULTS / "memory-report.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines))


if __name__ == "__main__":
    main()

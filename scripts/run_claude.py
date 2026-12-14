"""
Score essays with a Claude model through the Batch API (half price; results usually within an hour).

Commands, in plain English:
  test      Score one essay right away, to check the settings work (about a cent).
  estimate  Count the tokens of one real request and estimate the cost of a run. Free.
  submit    Send a run as one batch. Saves the batch ID in results/batches.json, so nothing is lost
            if the window closes. Refuses to reuse a run name, so a run can't be paid for twice.
  status    Show where every batch is.
  collect   Download a finished batch. Saves every reply (results/raw/RUN.jsonl), the scores
            (results/scores/RUN.csv), any failures (results/failures/RUN.csv) and the real cost.
  retry     Resend only the failed essays of a run, as a new batch named RUN-retry.

Examples:
  python scripts/run_claude.py estimate --model sonnet --sample pilot
  python scripts/run_claude.py submit --model sonnet --sample pilot --run pilot-sonnet --yes
  python scripts/run_claude.py status
  python scripts/run_claude.py collect --run pilot-sonnet

The API key is read from the ANTHROPIC_API_KEY environment variable (never stored in this project).
"""

import argparse
import json
import sys
from datetime import datetime, timezone

import anthropic
import pandas as pd
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

import scoring as S

LEDGER = S.RESULTS / "batches.json"


def read_ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def write_ledger(ledger):
    S.RESULTS.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")


def build_requests(model_key, items, repeats, prompt=S.PROMPT_VERSION, effort=None, examples=False, first=1):
    system = S.build_system_prompt(prompt, examples)
    reqs = []
    for item_id, text in items:
        for r in range(first, first + repeats):
            reqs.append(Request(custom_id=f"{S.to_custom_id(item_id)}-r{r}",
                                params=MessageCreateParamsNonStreaming(**S.claude_params(model_key, system, text, effort, prompt))))
    return reqs


def estimate(client, model_key, items, repeats):
    """Token count of a real request x number of requests, plus a guess at the output."""
    system = S.build_system_prompt()
    p = S.claude_params(model_key, system, items[0][1])
    n_in = client.messages.count_tokens(model=p["model"], system=p["system"], messages=p["messages"]).input_tokens
    avg_len = sum(len(t) for _, t in items) / len(items)
    n_in = n_in * (len(system) + avg_len) / (len(system) + len(items[0][1]))   # scale to the average essay
    out = 60 if S.MODELS[model_key]["thinking"] else 600                       # thinking models write more
    n = len(items) * repeats
    # Prefer the real cost per essay measured in this model's earlier collected runs (with caching).
    done = [r for r in read_ledger().values() if r.get("model") == model_key and r.get("task") != "recall"
            and r.get("status") == "collected" and r.get("n_scored")]
    if done:
        one = sum(r["actual_cost"] for r in done) / sum(r["n_scored"] for r in done)
        basis = f"measured in {len(done)} earlier run(s)"
    else:
        one = S.cost(model_key, {"input_tokens": n_in, "output_tokens": out})
        basis = "token count, no caching assumed (an overestimate)"
    print(f"{model_key}: {n} requests, about ${one * n:.2f} at batch prices (${one:.4f} per essay; {basis}).")
    return one * n


def cmd_test(args, client):
    """Score one essay right away (full price, about a cent) to check the settings work."""
    item_id, text = S.load_items(args.sample, 1)[0]
    msg = client.messages.create(**S.claude_params(args.model, S.build_system_prompt(args.prompt), text, args.effort,
                                                   args.prompt))
    reply = next((blk.text for blk in msg.content if blk.type == "text"), "")
    usage = msg.usage.model_dump()
    print(f"{args.model} on {item_id}: stop={msg.stop_reason} scores={S.parse_scores(reply, args.prompt)} "
          f"in={usage['input_tokens']} out={usage['output_tokens']} "
          f"cache_write={usage.get('cache_creation_input_tokens')} cost=${S.cost(args.model, usage, batch=False):.4f}")


def cmd_submit(args, client):
    ledger = read_ledger()
    if args.run in ledger:
        sys.exit(f"Run '{args.run}' already exists (batch {ledger[args.run]['batch_id']}). Pick a new name.")
    items = S.load_items(args.sample, args.limit, args.subset)
    est = estimate(client, args.model, items, args.repeats)
    if not args.yes:
        sys.exit("Nothing sent. Add --yes to submit.")
    batch = client.messages.batches.create(
        requests=build_requests(args.model, items, args.repeats, args.prompt, args.effort,
                                args.examples, args.first_repeat))
    ledger[args.run] = {"batch_id": batch.id, "model": args.model, "model_id": S.MODELS[args.model]["id"],
                        "sample": args.sample, "subset": args.subset, "n_items": len(items), "repeats": args.repeats,
                        "prompt_version": args.prompt, "examples": args.examples,
                        "first_repeat": args.first_repeat, "effort": args.effort or S.MODELS[args.model]["effort"],
                        "estimated_cost": round(est, 2),
                        "submitted": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "status": batch.processing_status}
    write_ledger(ledger)
    print(f"Submitted {args.run}: batch {batch.id}")


def cmd_status(args, client):
    """Show every batch. Read-only: it never writes the ledger, so it can't overwrite a collect
    running at the same time (that happened once, 2026-12-10)."""
    for run, rec in read_ledger().items():
        if rec["status"] == "collected":
            print(f"{run:28} collected    cost ${rec.get('actual_cost', 0):.2f}")
            continue
        b = client.messages.batches.retrieve(rec["batch_id"])
        c = b.request_counts
        print(f"{run:28} {b.processing_status:12} done {c.succeeded}, errors {c.errored}, "
              f"waiting {c.processing}, expired {c.expired}")


def cmd_collect(args, client):
    ledger = read_ledger()
    rec = ledger[args.run]
    b = client.messages.batches.retrieve(rec["batch_id"])
    if b.processing_status != "ended":
        sys.exit(f"Batch still {b.processing_status}; try again later.")
    for sub in ("raw", "scores", "failures"):
        (S.RESULTS / sub).mkdir(parents=True, exist_ok=True)
    rows, fails, total = [], [], 0.0
    with open(S.RESULTS / "raw" / f"{args.run}.jsonl", "w") as raw:
        for res in client.messages.batches.results(rec["batch_id"]):
            item_id, rep = res.custom_id.rsplit("-r", 1)
            item_id = S.from_custom_id(item_id)
            raw.write(json.dumps({"custom_id": res.custom_id, "result": res.result.model_dump(mode="json")}) + "\n")
            if res.result.type != "succeeded":
                fails.append({"item_id": item_id, "repeat": rep, "reason": res.result.type})
                continue
            msg = res.result.message
            usage = msg.usage.model_dump()
            dollars = S.cost(rec["model"], usage)
            total += dollars
            text = next((blk.text for blk in msg.content if blk.type == "text"), "")
            scores = S.parse_scores(text, rec["prompt_version"]) if msg.stop_reason == "end_turn" else None
            if scores is None:
                fails.append({"item_id": item_id, "repeat": rep, "reason": f"unusable reply ({msg.stop_reason})"})
                continue
            rows.append({"item_id": item_id, "repeat": int(rep), "model": rec["model"],
                         "prompt_version": rec["prompt_version"], "effort": rec.get("effort"),
                         "examples": rec.get("examples", False), **scores,
                         "input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
                         "cache_read": usage.get("cache_read_input_tokens") or 0,
                         "cache_write": usage.get("cache_creation_input_tokens") or 0,
                         "cost": round(dollars, 6)})
    pd.DataFrame(rows).to_csv(S.RESULTS / "scores" / f"{args.run}.csv", index=False)
    pd.DataFrame(fails, columns=["item_id", "repeat", "reason"]).to_csv(
        S.RESULTS / "failures" / f"{args.run}.csv", index=False)
    rec.update(status="collected", n_scored=len(rows), n_failed=len(fails), actual_cost=round(total, 4))
    write_ledger(ledger)
    print(f"{args.run}: {len(rows)} scored, {len(fails)} failed, real cost ${total:.4f} "
          f"(${total / max(len(rows), 1):.5f} per essay)")


def cmd_retry(args, client):
    ledger = read_ledger()
    rec = ledger[args.run]
    fails = pd.read_csv(S.RESULTS / "failures" / f"{args.run}.csv", dtype=str)
    if fails.empty:
        sys.exit("No failures to retry.")
    texts = dict(S.load_items(rec["sample"]))   # works for samples that carry their own text too
    system = S.build_system_prompt(rec["prompt_version"], rec.get("examples", False))
    reqs = [Request(custom_id=f"{S.to_custom_id(f.item_id)}-r{f.repeat}",
                    params=MessageCreateParamsNonStreaming(**S.claude_params(rec["model"], system, texts[f.item_id],
                                                                             rec.get("effort"), rec["prompt_version"])))
            for f in fails.itertuples()]
    new = f"{args.run}-retry"
    if new in ledger:
        sys.exit(f"{new} already exists.")
    batch = client.messages.batches.create(requests=reqs)
    ledger[new] = {**rec, "batch_id": batch.id, "n_items": len(reqs), "status": batch.processing_status,
                   "submitted": datetime.now(timezone.utc).isoformat(timespec="seconds"), "retry_of": args.run}
    for k in ("n_scored", "n_failed", "actual_cost"):
        ledger[new].pop(k, None)
    write_ledger(ledger)
    print(f"Resent {len(reqs)} failed requests as {new}: batch {batch.id}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["estimate", "test", "submit", "status", "collect", "retry"])
    ap.add_argument("--model", choices=[k for k in S.MODELS if k != "qwen"])
    ap.add_argument("--sample", help="a file in data/samples/, e.g. pilot, main")
    ap.add_argument("--run", help="a name for this run, e.g. pilot-sonnet")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--subset", help="only rows where this column is True, e.g. in_core, in_repeat_all")
    ap.add_argument("--limit", type=int, help="only the first N essays (for tests)")
    ap.add_argument("--prompt", default=S.PROMPT_VERSION, choices=list(S.PROMPT_VERSIONS))
    ap.add_argument("--effort", choices=["low", "medium", "high"], help="default: the model's setting")
    ap.add_argument("--examples", action="store_true", help="the 'with examples' condition")
    ap.add_argument("--first-repeat", type=int, default=1, help="number the repeats from here (e.g. 2)")
    ap.add_argument("--yes", action="store_true", help="really submit (costs money)")
    args = ap.parse_args()
    client = anthropic.Anthropic()
    if args.command == "estimate":
        estimate(client, args.model, S.load_items(args.sample, args.limit, args.subset), args.repeats)
    else:
        {"test": cmd_test, "submit": cmd_submit, "status": cmd_status, "collect": cmd_collect, "retry": cmd_retry}[args.command](args, client)


if __name__ == "__main__":
    main()

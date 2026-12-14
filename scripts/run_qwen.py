"""
Score essays with Qwen 3.5 9B, running free on this Mac through Ollama.

Same instructions, rubric and JSON format as the Claude runs (from scoring.py). Saves each score as
soon as it's made, so if the Mac sleeps or the run stops, running the same command again picks up
where it left off.

Needs the Ollama server running first: `ollama serve` (or `brew services start ollama`).

Example:
  python scripts/run_qwen.py --sample pilot --run pilot-qwen
"""

import argparse
import time

import ollama
import pandas as pd

import scoring as S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--subset", help="only rows where this column is True, e.g. in_repeat_all")
    ap.add_argument("--prompt", default=S.PROMPT_VERSION, choices=list(S.PROMPT_VERSIONS),
                    help="persuade-v1 for the PERSUADE check")
    args = ap.parse_args()

    out = S.RESULTS / "scores" / f"{args.run}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        prev = pd.read_csv(out, dtype={"item_id": str})
        done = set(zip(prev.item_id, prev.repeat))

    system = S.build_system_prompt(args.prompt)
    items = S.load_items(args.sample, args.limit, args.subset)
    todo = [(i, t, r) for i, t in items for r in range(1, args.repeats + 1) if (i, r) not in done]
    print(f"{len(todo)} to score ({len(done)} already done).")

    for n, (item_id, text, rep) in enumerate(todo, 1):
        start = time.time()
        resp = ollama.chat(
            model=S.MODELS["qwen"]["id"],
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": S.essay_message(text)}],
            format=S.schema_for(args.prompt), think=False, options={"temperature": 0},
        )
        scores = S.parse_scores(resp.message.content, args.prompt)
        row = {"item_id": item_id, "repeat": rep, "model": "qwen", "prompt_version": args.prompt,
               **(scores or {d: None for d in S.dims_for(args.prompt)}),
               "input_tokens": resp.prompt_eval_count, "output_tokens": resp.eval_count,
               "seconds": round(time.time() - start, 1), "ok": scores is not None}
        pd.DataFrame([row]).to_csv(out, mode="a", header=not out.exists(), index=False)
        if n % 10 == 0 or n == len(todo):
            print(f"{n}/{len(todo)} done")


if __name__ == "__main__":
    main()

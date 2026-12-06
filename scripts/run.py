#!/usr/bin/env python3
"""Step 4: ask every A/B item of every model.

  run.py --config models.json --items items.json --out results/ --run 1
  run.py --config models.json --items items.json --out results/ --run 2 --facts F07,F13

Each item is one user turn: the question, the seven lettered options, and an instruction to
answer from the model's own knowledge and end with "Answer: <letter>". Items go in the recorded
order (bands in order, the seeded shuffle inside each band). Replies are saved as
<out>/<label>/<item id>/run-<N>.json. Finished items are skipped, so an interrupted run
resumes. A transport failure leaves a .error.json and is retried on the next invocation;
it is never scored.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ktlib  # noqa: E402

PROMPT = ("Answer the following multiple-choice question from your own knowledge. Choose exactly one option.\n\n"
          "Question: {q}\n\n{opts}\n\n"
          "End your reply with a final line of the form \"Answer: <letter>\".")


def render(item):
    opts = "\n".join(f"{ktlib.LETTERS[i]}. {o}" for i, o in enumerate(item["options"]))
    return PROMPT.format(q=item["question"], opts=opts)


def ordered_items(items):
    byid = {f"{f['fid']}-{s}": (f, f[s]) for f in items["facts"] for s in "AB"}
    return [(iid, *byid[iid]) for b in items["meta"]["bands"] for iid in items["question_order"][b["name"]]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", default="results")
    ap.add_argument("--run", type=int, default=1)
    ap.add_argument("--models", default="", help="comma list of labels (default: all in config)")
    ap.add_argument("--facts", default="", help="comma list of fact ids (default: all)")
    a = ap.parse_args()
    cfg = ktlib.load_config(a.config)
    labels = ktlib.select_models(cfg, a.models)
    items = json.loads(Path(a.items).read_text())
    want = set(a.facts.split(",")) if a.facts else None
    jobs = []
    for iid, f, item in ordered_items(items):
        if want and f["fid"] not in want:
            continue
        for m in labels:
            out = Path(a.out) / m / iid / f"run-{a.run}.json"
            if not out.exists():
                jobs.append((m, iid, item, out))
    client = ktlib.Client(cfg)
    ktlib.log(f"run {a.run}: {len(jobs)} requests")

    def work(job):
        m, iid, item, out = job
        content, _ = client.chat(m, render(item), out)
        tail = [ln for ln in content.strip().splitlines() if ln.strip()][-1:] or [""]
        ktlib.log(f"run{a.run} {m:24} {iid:8} {tail[0][:40]!r}")

    failed = ktlib.run_jobs(client, jobs, work)
    ktlib.log(f"run {a.run} done: {len(jobs) - failed} ok, {failed} failed (re-run to retry)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

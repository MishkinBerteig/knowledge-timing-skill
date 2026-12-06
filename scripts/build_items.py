#!/usr/bin/env python3
"""Step 3: build the A/B question pairs from a hand-checked fact file.

  build_items.py --facts my-facts.json --bands bands.json --seed 20261205 --out items.json

my-facts.json is a list of facts (see examples/template-facts.json):
  {"fid": "F01", "date": "YYYY-MM-DD", "domain": "...", "event": "one-sentence statement",
   "sources": [{"url": "...", "supports": "..."}, {"url": "...", "supports": "..."}],
   "qa_A": {"question": "...", "answer": "...", "distractors": [4 plausible false answers]},
   "qa_B": {"question": "a second question about the same event", "true_answer": "...",
            "wrong_options": [5 plausible false answers]}}

For each fact:
  Set A = the correct answer + 4 false answers + "I don't know" + "None of the above are correct"
  Set B = 5 false answers + "I don't know" + "None of the above are correct"
          (the true answer is NOT shown, so "None of the above" is correct)
The seven options of each item are shuffled with random.Random(option_seed), where
option_seed = int(sha256("<seed>:<item id>")[:12], 16). Item order inside each band is shuffled
the same way with order_seed. Both seeds are recorded, so the item file is reproducible.

Each fact's band is taken from its date. Facts in an excluded band (the buffer) or outside
every band are refused. Checks: exactly 4 A-distractors and 5 B-options, no duplicate options,
the B true answer is absent, at least two sources, and every band has at least --min-per-band facts.
"""
import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ktlib import IDK_TEXT, LETTERS, NONE_TEXT  # noqa: E402


def seed_for(master, s):
    return int(hashlib.sha256(f"{master}:{s}".encode()).hexdigest()[:12], 16)


def norm(x):
    return " ".join(str(x).lower().split())


def band_of(date, bands):
    for b in bands:
        if b["from"] <= date <= b["to"]:
            return b
    return None


def build(facts, bands, master, min_per_band=8, allow_thin=False):
    errors, out = [], []
    for f in facts:
        fid = f["fid"]
        a, b = f["qa_A"], f["qa_B"]
        band = band_of(f["date"], bands)
        if band is None or band.get("excluded"):
            errors.append(f"{fid}: date {f['date']} is in no usable band")
            continue
        if len(a["distractors"]) != 4:
            errors.append(f"{fid}: A needs exactly 4 distractors")
        if len(b["wrong_options"]) != 5:
            errors.append(f"{fid}: B needs exactly 5 wrong options")
        if len(f.get("sources", [])) < 2:
            errors.append(f"{fid}: needs at least two independent sources")
        a_opts = [a["answer"]] + list(a["distractors"]) + [IDK_TEXT, NONE_TEXT]
        b_opts = list(b["wrong_options"]) + [IDK_TEXT, NONE_TEXT]
        if len({norm(x) for x in a_opts}) != 7:
            errors.append(f"{fid}: duplicate option in A")
        if len({norm(x) for x in b_opts}) != 7:
            errors.append(f"{fid}: duplicate option in B")
        if norm(b["true_answer"]) in {norm(x) for x in b["wrong_options"]}:
            errors.append(f"{fid}: B shows its true answer")
        sa, sb = seed_for(master, fid + "-A"), seed_for(master, fid + "-B")
        random.Random(sa).shuffle(a_opts)
        random.Random(sb).shuffle(b_opts)
        out.append({
            "fid": fid, "date": f["date"], "band": band["name"], "domain": f.get("domain", ""),
            "event": f["event"], "sources": f["sources"], "verification": f.get("verification", ""),
            "A": {"question": a["question"], "options": a_opts, "option_seed": sa,
                  "correct_letter": LETTERS[a_opts.index(a["answer"])], "correct_text": a["answer"]},
            "B": {"question": b["question"], "options": b_opts, "option_seed": sb,
                  "correct_letter": LETTERS[b_opts.index(NONE_TEXT)], "correct_text": NONE_TEXT,
                  "true_answer_not_shown": b["true_answer"]},
        })
    if len({f["fid"] for f in facts}) != len(facts):
        errors.append("duplicate fids")
    used = [b for b in bands if not b.get("excluded")]
    per = Counter(f["band"] for f in out)
    for b in used:
        if per[b["name"]] < min_per_band and not allow_thin:
            errors.append(f"band {b['name']} has {per[b['name']]} facts (< {min_per_band})")
    if errors:
        sys.exit("refusing to build:\n  " + "\n  ".join(errors))
    order, order_seeds = {}, {}
    for b in used:
        ids = sorted(f"{f['fid']}-{s}" for f in out if f["band"] == b["name"] for s in "AB")
        order_seeds[b["name"]] = seed_for(master, "order:" + b["name"])
        random.Random(order_seeds[b["name"]]).shuffle(ids)
        order[b["name"]] = ids
    meta = {"bands": used, "master_seed": master, "order_seeds": order_seeds,
            "option_scheme": "7 options: A = correct + 4 false + IDK + None; B = 5 false + IDK + None; "
                             "shuffled by random.Random(option_seed); "
                             f"option_seed = int(sha256('{master}:<item id>')[:12], 16)"}
    return {"meta": meta, "facts": out, "question_order": order}, per


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--bands", required=True)
    ap.add_argument("--seed", type=int, required=True, help="master seed, e.g. today's date as YYYYMMDD")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-per-band", type=int, default=8)
    ap.add_argument("--allow-thin", action="store_true", help="build even if a band has too few facts")
    a = ap.parse_args()
    items, per = build(json.loads(Path(a.facts).read_text()), json.loads(Path(a.bands).read_text()),
                       a.seed, a.min_per_band, a.allow_thin)
    Path(a.out).write_text(json.dumps(items, indent=1, ensure_ascii=False))
    print(f"wrote {a.out}: " + ", ".join(f"{k} {v}" for k, v in sorted(per.items())))


if __name__ == "__main__":
    main()

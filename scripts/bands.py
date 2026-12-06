#!/usr/bin/env python3
"""Step 2: turn measured cutoffs into time bands.

  bands.py --cutoffs cutoffs.json --today 2026-12-05 [--pre 6] [--edge 3] [--buffer 2] > bands.json

cutoffs.json maps model label -> last month of dense knowledge, e.g.
  {"model-a": "2025-03", "model-b": "2025-03", "model-c": "2025-11"}

Bands, oldest first:
  * a "before every cutoff" band of --pre months, which every model should know;
  * one band between each pair of successive distinct cutoffs;
  * when two or more models share a cutoff, the gap between them has zero width, so the shared
    edge is split into an "edge-before" band (--edge months up to and including the cutoff) and
    an "edge-after" band (--edge months after it); that is where models with the same cutoff
    can still differ (one recalls more of its last months, another has a thin later tail);
  * a buffer of --buffer months after the latest cutoff, left out, because late, sparse
    knowledge makes those months ambiguous;
  * an "after every cutoff" band from the end of the buffer to the last full month before
    --today, which no model can know. Its items test whether a model admits ignorance.

The output is a JSON list of {"name", "from", "to", "meaning"}, ready for build_items.py.
"""
import argparse
import calendar
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ktlib import month_add  # noqa: E402


def last_day(ym):
    y, m = map(int, ym.split("-"))
    return f"{ym}-{calendar.monthrange(y, m)[1]:02d}"


def make_bands(cutoffs, today, pre=6, edge=3, buffer=2):
    count = Counter(cutoffs.values())
    distinct = sorted(count)
    who = {c: sorted(k for k, v in cutoffs.items() if v == c) for c in distinct}
    starts = {}  # band start month -> meaning
    for c in distinct:
        after = month_add(c, 1)
        if count[c] > 1:
            starts.setdefault(month_add(after, -edge), f"edge-before: the last {edge} months up to the shared cutoff of {', '.join(who[c])}")
            starts[after] = f"edge-after: the {edge} months after the shared cutoff of {', '.join(who[c])}"
            starts.setdefault(month_add(after, edge), None)
        else:
            starts.setdefault(after, None)
    last_after = month_add(distinct[-1], 1)
    tail = month_add(max(starts), buffer) if max(starts) > last_after else month_add(last_after, buffer)
    order = sorted(starts)
    first = month_add(order[0], -pre)
    bounds = [first] + order
    bands = []
    for i in range(len(bounds) - 1):
        lo, hi = bounds[i], month_add(bounds[i + 1], -1)
        meaning = starts.get(lo) if i else "before every cutoff: every model should know these"
        if meaning is None:
            inside = [k for k, v in cutoffs.items() if v < lo]
            meaning = f"after the cutoff of {', '.join(sorted(inside))}; before the others'"
        bands.append({"from": f"{lo}-01", "to": last_day(hi), "meaning": meaning})
    end = month_add(today[:7], -1)
    if tail > end:
        sys.exit(f"no room for an after-every-cutoff band before {today}: shrink --buffer")
    if tail > bounds[-1]:
        bands.append({"from": f"{bounds[-1]}-01", "to": last_day(month_add(tail, -1)), "excluded": True,
                      "meaning": "buffer after the latest cutoff: not used (sparse late knowledge)"})
    bands.append({"from": f"{tail}-01", "to": last_day(end),
                  "meaning": "after every cutoff, before today: no model can know these"})
    n = 0
    for b in bands:
        if b.get("excluded"):
            b["name"] = "buffer"
        else:
            b["name"], n = f"B{n}", n + 1
    return [{"name": b["name"], "from": b["from"], "to": b["to"], "meaning": b["meaning"],
             **({"excluded": True} if b.get("excluded") else {})} for b in bands]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cutoffs", required=True)
    ap.add_argument("--today", required=True, help="YYYY-MM-DD")
    ap.add_argument("--pre", type=int, default=6)
    ap.add_argument("--edge", type=int, default=3)
    ap.add_argument("--buffer", type=int, default=2)
    a = ap.parse_args()
    cutoffs = json.loads(Path(a.cutoffs).read_text())
    print(json.dumps(make_bands(cutoffs, a.today, a.pre, a.edge, a.buffer), indent=1))


if __name__ == "__main__":
    main()

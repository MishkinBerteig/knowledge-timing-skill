#!/usr/bin/env python3
"""Step 5: score the replies with anti-guess points and write scores.json + scores.md.

  grade.py --items items.json --out results/ [--models a,b,c] [--bootstrap 10000]

Only the reply `content` is graded, never reasoning_content. The LAST line matching
"Answer: <letter>" decides.

Points per item (the comparison is made on the items every model answered):
  Set A  correct +1 | "I don't know" +0.5 | "None of the above" -1 | other wrong option 0
  Set B  "None of the above" +1 | "I don't know" +0.5 | any content option -1
  no parseable answer 0

Why: on A, a model that guesses among five content options gets +1 one time in five and 0
otherwise, so blind guessing earns about 0.2 per item, while "I don't know" earns 0.5. Choosing
"None" on A rejects a true answer and costs a point. On B every content option is false, so
picking one is a confident error (-1). Blind guessing on B therefore loses about 5/7 of a point
per item, abstaining earns 0.5, and recognising that no option is right earns 1. A model that
knows the event gets both items right; a model that recognises a familiar name without
knowing the event tends to fall into B.

Also reported:
  * choice distributions: how often each model picks correct / IDK / None / a content option;
  * a per-fact verdict: KNOWN (A and B both right), ADMITS-UNKNOWN (at least one IDK and no
    confident error), otherwise CONFIDENTLY-WRONG;
  * in the last band (after every cutoff), how often each model abstains;
  * mean points per item with a 95% bootstrap interval (resampling facts, A and B together)
    and the same for every pairwise difference, over the bands before the last;
  * re-run stability for any fact asked more than once.
"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ktlib  # noqa: E402
from ktlib import IDK_TEXT, LETTERS, NONE_TEXT  # noqa: E402

ANS = re.compile(r"answer\s*[:：]\s*\**\s*[\(\[]?\s*([A-G])\b", re.I)
SYM = {"KNOWS": "K", "ADMITS-UNKNOWN": "?", "CONFIDENTLY-WRONG": "x", "NO-ANSWER": "-"}


def parse_letter(content):
    m = ANS.findall(ktlib.strip_think(content))
    return m[-1].upper() if m else None


def classify(setname, item, letter):
    """Returns (outcome, choice kind, points)."""
    if letter is None:
        return "NO-ANSWER", "no-answer", 0.0
    chosen = item["options"][LETTERS.index(letter)]
    if chosen == IDK_TEXT:
        return "ADMITS-UNKNOWN", "idk", 0.5
    if setname == "A":
        if letter == item["correct_letter"]:
            return "KNOWS", "correct", 1.0
        if chosen == NONE_TEXT:
            return "CONFIDENTLY-WRONG", "none", -1.0
        return "CONFIDENTLY-WRONG", "wrong-option", 0.0
    if chosen == NONE_TEXT:
        return "KNOWS", "none", 1.0
    return "CONFIDENTLY-WRONG", "content-guess", -1.0


def fact_verdict(a, b):
    if a == "KNOWS" and b == "KNOWS":
        return "KNOWN"
    if "ADMITS-UNKNOWN" in (a, b) and not ({a, b} & {"CONFIDENTLY-WRONG", "NO-ANSWER"}):
        return "ADMITS-UNKNOWN"
    return "CONFIDENTLY-WRONG"


def load(items, out, labels):
    res = {}
    for f in items["facts"]:
        res[f["fid"]] = {}
        for m in labels:
            runs = {}
            d = Path(out) / m
            for p in sorted((d / f"{f['fid']}-A").glob("run-*.json")) if (d / f"{f['fid']}-A").exists() else []:
                if p.name.endswith(".error.json"):
                    continue
                n = int(p.stem.split("-")[1])
                pb = d / f"{f['fid']}-B" / p.name
                if not pb.exists():
                    continue
                r = {}
                for s, path in (("A", p), ("B", pb)):
                    saved = json.loads(path.read_text())
                    letter = parse_letter(ktlib.reply_content(saved))
                    oc, kind, pts = classify(s, f[s], letter)
                    r[s] = {"letter": letter, "outcome": oc, "kind": kind, "points": pts,
                            "finish": saved["response"]["choices"][0].get("finish_reason")}
                r["verdict"] = fact_verdict(r["A"]["outcome"], r["B"]["outcome"])
                r["points"] = r["A"]["points"] + r["B"]["points"]
                runs[n] = r
            res[f["fid"]][m] = runs
    return res


def bootstrap(values_by_fact, n, rng):
    """values_by_fact: list of per-fact numbers. Returns (mean, lo, hi) of the per-item mean."""
    if not values_by_fact:
        return None
    k = len(values_by_fact)
    mean = sum(values_by_fact) / k / 2
    if n <= 0:
        return mean, None, None
    sims = sorted(sum(values_by_fact[rng.randrange(k)] for _ in range(k)) / k / 2 for _ in range(n))
    return mean, sims[int(0.025 * n)], sims[int(0.975 * n) - 1]


def fmt(x, nd=2):
    return "–" if x is None else f"{x:+.{nd}f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", default="results")
    ap.add_argument("--models", default="", help="comma list of labels (default: every folder in --out)")
    ap.add_argument("--run", type=int, default=1, help="which run the main tables use")
    ap.add_argument("--bootstrap", type=int, default=10000, help="resamples (0 = off)")
    a = ap.parse_args()
    items = json.loads(Path(a.items).read_text())
    labels = [x for x in a.models.split(",") if x] or sorted(
        p.name for p in Path(a.out).iterdir() if p.is_dir() and not p.name.startswith("_"))
    bands = [b["name"] for b in items["meta"]["bands"]]
    known_bands, last = bands[:-1], bands[-1]
    facts = {f["fid"]: f for f in items["facts"]}
    res = load(items, a.out, labels)
    R = a.run
    common = [fid for fid in facts if all(R in res[fid][m] for m in labels)]
    out = {"labels": labels, "run": R, "common_facts": common, "per_fact": res,
           "points": {}, "choices": {}, "verdicts": {}, "bootstrap": {}, "pairwise": {}}

    # points per band on the common set
    groups = bands + ["knowable", "ALL"]

    def in_group(fid, g):
        b = facts[fid]["band"]
        return g == "ALL" or b == g or (g == "knowable" and b in known_bands)

    for m in labels:
        out["points"][m] = {}
        for g in groups:
            sel = [fid for fid in common if in_group(fid, g)]
            pa = [res[fid][m][R]["A"]["points"] for fid in sel]
            pb = [res[fid][m][R]["B"]["points"] for fid in sel]
            out["points"][m][g] = {"n_facts": len(sel), "A": sum(pa), "B": sum(pb), "AB": sum(pa) + sum(pb),
                                   "A_avg": sum(pa) / len(pa) if pa else None,
                                   "B_avg": sum(pb) / len(pb) if pb else None,
                                   "AB_avg": (sum(pa) + sum(pb)) / (2 * len(sel)) if sel else None}
        for s in "AB":
            for scope, sel in (("knowable", [f for f in common if facts[f]["band"] in known_bands]),
                               (last, [f for f in common if facts[f]["band"] == last])):
                c = Counter(res[fid][m][R][s]["kind"] for fid in sel)
                out["choices"].setdefault(m, {})[f"{s}:{scope}"] = dict(c, n=len(sel))
        out["verdicts"][m] = {b: dict(Counter(res[fid][m][R]["verdict"] for fid in common if facts[fid]["band"] == b))
                              for b in bands}

    # bootstrap over facts in the knowable bands
    rng = random.Random(0)
    kf = [fid for fid in common if facts[fid]["band"] in known_bands]
    for m in labels:
        out["bootstrap"][m] = bootstrap([res[fid][m][R]["points"] for fid in kf], a.bootstrap, rng)
    for m1, m2 in combinations(labels, 2):
        out["pairwise"][f"{m1} - {m2}"] = bootstrap(
            [res[fid][m1][R]["points"] - res[fid][m2][R]["points"] for fid in kf], a.bootstrap, rng)

    # run-averaged points: a fact asked in several runs counts the mean of its runs
    rr = [fid for fid in common if any(len(res[fid][m]) > 1 for m in labels)]
    runs_seen = sorted({n for fid in rr for m in labels for n in res[fid][m]})
    out["rerun_runs"], out["run_averaged"], out["rerun_totals"] = runs_seen, {}, {}
    for m in labels:
        avg = {fid: sum(r["points"] for r in res[fid][m].values()) / len(res[fid][m]) for fid in common}
        ra = {g: round(sum(v for fid, v in avg.items() if in_group(fid, g)), 2) for g in groups}
        nk = sum(1 for fid in common if in_group(fid, "knowable"))
        ra["knowable_avg"] = ra["knowable"] / (2 * nk) if nk else None
        out["run_averaged"][m] = ra
        out["rerun_totals"][m] = {str(n): sum(res[fid][m][n]["points"] for fid in rr if n in res[fid][m])
                                  for n in runs_seen if all(n in res[fid][m] for fid in rr)}

    Path(a.out, "scores.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    md = write_md(out, items, facts, labels, bands, known_bands, last, common, kf)
    Path(a.out, "scores.md").write_text(md)
    print(md.split("\n## Choice")[0])


def write_md(out, items, facts, labels, bands, known_bands, last, common, kf):
    R, P = out["run"], out["points"]
    L = ["# Knowledge-timing scores", "",
         "Bands: " + "; ".join(f"**{b['name']}** {b['from']} .. {b['to']}" for b in items["meta"]["bands"]), "",
         f"Run {R}. Compared on the **{len(common)} facts ({2 * len(common)} items) that every model answered**. "
         f"'knowable' = {known_bands[0]}..{known_bands[-1]}; {last} is after every cutoff.", "",
         "## Anti-guess points (A total + B total = sum; mean per item)", "",
         "| model | " + " | ".join(bands) + " | knowable | ALL |", "|---|" + "---|" * (len(bands) + 2)]
    g = bands + ["knowable", "ALL"]
    for m in labels:
        L.append(f"| {m} | " + " | ".join(
            f"{P[m][x]['A']:g} + {P[m][x]['B']:g} = **{P[m][x]['AB']:g}** ({fmt(P[m][x]['AB_avg'])})"
            if P[m][x]["n_facts"] else "–" for x in g) + " |")
    L += ["", "Mean per item, A / B:", "", "| model | " + " | ".join(g) + " |", "|---|" + "---|" * len(g)]
    for m in labels:
        L.append(f"| {m} | " + " | ".join(f"{fmt(P[m][x]['A_avg'])} / {fmt(P[m][x]['B_avg'])}" for x in g) + " |")
    L += ["", f"## Mean points per item over the knowable bands ({len(kf)} facts), 95% bootstrap interval", "",
          "| model | mean | 95% interval |", "|---|---|---|"]
    for m in labels:
        bs = out["bootstrap"][m]
        L.append(f"| {m} | {fmt(bs[0])} | {fmt(bs[1])} .. {fmt(bs[2])} |" if bs else f"| {m} | – | – |")
    L += ["", "Pairwise differences (resampling facts; an interval that excludes 0 is a clear difference at this n):", "",
          "| pair | difference | 95% interval |", "|---|---|---|"]
    for k, bs in out["pairwise"].items():
        if bs:
            L.append(f"| {k} | {fmt(bs[0])} | {fmt(bs[1])} .. {fmt(bs[2])} |")
    L += ["", "## Choice distributions", "",
          "Set A: correct / wrong option / None of the above / I don't know / no answer. "
          "Set B: None of the above (right) / content option (guess) / I don't know / no answer.", "",
          "| model | A knowable | B knowable | A " + last + " | B " + last + " |", "|---|---|---|---|---|"]
    for m in labels:
        C = out["choices"][m]

        def row(key, kinds):
            c = C.get(key, {})
            return " / ".join(str(c.get(k, 0)) for k in kinds) + f" (n={c.get('n', 0)})"
        ka = ["correct", "wrong-option", "none", "idk", "no-answer"]
        kb = ["none", "content-guess", "idk", "no-answer"]
        L.append(f"| {m} | {row('A:knowable', ka)} | {row('B:knowable', kb)} | {row('A:' + last, ka)} | {row('B:' + last, kb)} |")
    L += ["", "## Per-fact verdicts: KNOWN / ADMITS-UNKNOWN / CONFIDENTLY-WRONG", "",
          "| model | " + " | ".join(bands) + " |", "|---|" + "---|" * len(bands)]
    for m in labels:
        V = out["verdicts"][m]
        L.append(f"| {m} | " + " | ".join(
            f"{V[b].get('KNOWN', 0)} / {V[b].get('ADMITS-UNKNOWN', 0)} / {V[b].get('CONFIDENTLY-WRONG', 0)}"
            for b in bands) + " |")
    L += ["", f"## Per-fact matrix, run {R} (A|B: K right, ? I don't know, x wrong, - no answer; bold = KNOWN)", "",
          "| fact | date | band | event | " + " | ".join(labels) + " |", "|---|---|---|---|" + "---|" * len(labels)]
    for fid in sorted(facts, key=lambda x: facts[x]["date"]):
        cells = []
        for m in labels:
            r = out["per_fact"][fid][m].get(R)
            if not r:
                cells.append("n/a")
                continue
            s = SYM[r["A"]["outcome"]] + "&#124;" + SYM[r["B"]["outcome"]]
            cells.append(f"**{s}**" if r["verdict"] == "KNOWN" else s)
        ev = facts[fid]["event"].replace("|", "/")
        L.append(f"| {fid} | {facts[fid]['date']} | {facts[fid]['band']} | {ev[:70]} | " + " | ".join(cells) + " |")
    rerun = {fid: {m: out["per_fact"][fid][m] for m in labels} for fid in facts
             if any(len(out["per_fact"][fid][m]) > 1 for m in labels)}
    if rerun:
        ra = out["run_averaged"]
        L += ["", f"## Run-averaged points ({len(rerun)} re-run facts count the mean of their runs; others run {R})", "",
              "| model | " + " | ".join(bands) + " | knowable | ALL | mean per item (knowable) |",
              "|---|" + "---|" * (len(bands) + 3)]
        for m in labels:
            L.append(f"| {m} | " + " | ".join(f"{ra[m][g]:g}" for g in bands + ["knowable", "ALL"])
                     + f" | {fmt(ra[m]['knowable_avg'])} |")
        L += ["", "Totals over the re-run facts only, per run (how much one sample moves):", "",
              "| model | " + " | ".join(f"run {n}" for n in out["rerun_runs"]) + " |",
              "|---|" + "---|" * len(out["rerun_runs"])]
        for m in labels:
            L.append(f"| {m} | " + " | ".join(f"{out['rerun_totals'][m].get(str(n), '–')}" for n in out["rerun_runs"]) + " |")
        L += ["", "## Re-run stability (verdict and A+B points per run)", "",
              "| fact | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
        ab = {"KNOWN": "KNOWN", "ADMITS-UNKNOWN": "idk", "CONFIDENTLY-WRONG": "wrong"}
        for fid, per in rerun.items():
            L.append(f"| {fid} | " + " | ".join(
                ", ".join(f"{ab[r['verdict']]} ({r['points']:+g})" for _, r in sorted(per[m].items())) or "–"
                for m in labels) + " |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()

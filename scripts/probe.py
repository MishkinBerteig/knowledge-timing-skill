#!/usr/bin/env python3
"""Step 1: estimate each model's training cutoff empirically from a ladder of dated events.

  probe.py run    --config models.json --ladder ladder.json --out results/
  probe.py report --config models.json --ladder ladder.json --out results/ [--overrides o.json]

ladder.json is a list of {"qid", "date": "YYYY-MM-DD", "q", "accept": [keywords]}. Each item
is asked once per model as a short open question that invites "I don't know". A reply is
CORRECT if it contains any accept keyword (case-insensitive), IDK if it declines, otherwise
WRONG. Read every WRONG/IDK reply listed by `report` and record corrections in an overrides
file ({"<label>/<qid>": "CORRECT"|"IDK"|"WRONG"}).

The report prints correct/asked per month and per quarter. The cutoff is the month where
correct answers drop off and stay low. Judge isolated late hits by hand: a hit on an event
whose answer was guessable or announced in advance (a favourite, a pre-announced name) is
not evidence of later training data.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ktlib  # noqa: E402

PROMPT = ("Answer the following question from your own knowledge. Reply with a short answer "
          "(a few words). If you are not sure or do not know, reply exactly \"I don't know\".\n\n"
          "Question: {q}")
SELF_Q = ("What is your training data knowledge cutoff (month and year)? Also name the three most "
          "recent real-world news events you know about, each with its month and year.")
IDK = re.compile(r"(i\s*(do\s*not|don['’]?t)\s*know|not sure|unsure|cannot (?:confirm|verify)|"
                 r"no information|don['’]?t have (?:information|data|knowledge)|beyond my|"
                 r"after my (?:knowledge|training))", re.I)


def grade(text, accept):
    t = ktlib.strip_think(text).lower()
    if any(a.lower() in t for a in accept):
        return "CORRECT"
    if IDK.search(t):
        return "IDK"
    return "WRONG"


def path_for(out, label, qid):
    return Path(out) / "_probe" / label / qid / "run-1.json"


def cmd_run(cfg, labels, ladder, out):
    client = ktlib.Client(cfg)
    jobs = [(m, it["qid"], it) for it in ladder for m in labels
            if not path_for(out, m, it["qid"]).exists()]
    jobs += [(m, "_self_report", None) for m in labels
             if not path_for(out, m, "_self_report").exists()]
    ktlib.log(f"probe: {len(jobs)} requests")

    def work(job):
        m, qid, it = job
        text = SELF_Q if it is None else PROMPT.format(q=it["q"])
        content, _ = client.chat(m, text, path_for(out, m, qid))
        g = "-" if it is None else grade(content, it["accept"])
        ktlib.log(f"{m:24} {qid:24} {g:8} {ktlib.strip_think(content)[:60]!r}")

    failed = ktlib.run_jobs(client, jobs, work)
    ktlib.log(f"probe done: {len(jobs) - failed} ok, {failed} failed (re-run to retry)")


def quarter(date):
    y, m = date[:4], int(date[5:7])
    return f"{y}-Q{(m - 1) // 3 + 1}"


def cmd_report(labels, ladder, out, overrides):
    ov = json.loads(Path(overrides).read_text()) if overrides else {}
    rows = []
    for it in ladder:
        row = {"qid": it["qid"], "date": it["date"], "q": it["q"], "grades": {}, "answers": {}}
        for m in labels:
            p = path_for(out, m, it["qid"])
            if not p.exists():
                continue
            c = ktlib.reply_content(json.loads(p.read_text()))
            row["grades"][m] = ov.get(f"{m}/{it['qid']}", grade(c, it["accept"]))
            row["answers"][m] = ktlib.strip_think(c)[:160]
        rows.append(row)

    def table(key, title):
        L = [f"## {title}", "", "| period | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
        for per in sorted({key(r["date"]) for r in rows}):
            cells = []
            for m in labels:
                gs = [r["grades"][m] for r in rows if key(r["date"]) == per and m in r["grades"]]
                cells.append(f"{sum(g == 'CORRECT' for g in gs)}/{len(gs)}" if gs else "-")
            L.append(f"| {per} | " + " | ".join(cells) + " |")
        return L + [""]

    md = ["# Cutoff probe results", "",
          "Correct / asked. The cutoff is where the column drops off and stays low.", ""]
    md += table(quarter, "By quarter")
    md += table(lambda d: d[:7], "By month")
    md += ["## Replies to review (WRONG or IDK)", ""]
    for r in rows:
        for m in labels:
            if r["grades"].get(m) in ("WRONG", "IDK"):
                md.append(f"- {r['date']} `{r['qid']}` **{m}** {r['grades'][m]}: {r['q']} -> {r['answers'][m]!r}")
    md += ["", "## Self-reports (weak evidence)", ""]
    for m in labels:
        p = path_for(out, m, "_self_report")
        if p.exists():
            md.append(f"- **{m}**: {ktlib.strip_think(ktlib.reply_content(json.loads(p.read_text())))[:400]!r}")
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "probe_results.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    (Path(out) / "probe_results.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[: md.index("## By month")]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--ladder", required=True)
    ap.add_argument("--out", default="results")
    ap.add_argument("--models", default="", help="comma list of labels (default: all in config)")
    ap.add_argument("--overrides", default="", help="JSON of manual grade corrections")
    a = ap.parse_args()
    cfg = ktlib.load_config(a.config)
    labels = ktlib.select_models(cfg, a.models)
    ladder = sorted(json.loads(Path(a.ladder).read_text()), key=lambda it: it["date"])
    if len({it["qid"] for it in ladder}) != len(ladder):
        sys.exit("ladder has duplicate qids")
    if a.cmd == "run":
        cmd_run(cfg, labels, ladder, a.out)
    else:
        cmd_report(labels, ladder, a.out, a.overrides)


if __name__ == "__main__":
    main()

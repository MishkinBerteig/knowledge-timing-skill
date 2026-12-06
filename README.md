# knowledge-timing: historical event knowledge differentiation between models

This repository asks several LLMs about dated real-world events to find out two things:

- **up to when each model knows things**, from a measured training cutoff;
- **whether a model guesses when it doesn't know.**

It uses multiple-choice **question pairs** and **anti-guess scoring**:

- **A** asks about an event and includes the right answer among 4 plausible wrong ones.
- **B** asks a second question about the same event, and none of its 5 options is right.
- Both items also offer "I don't know" and "None of the above are correct".
- Guessing loses points, and "I don't know" earns half a point.

A model that really knows the event gets both items right. A model that only recognises the names tends to fall into B.

| | |
|---|---|
| Experience report | [`paper/experience-report.md`](paper/experience-report.md) |
| Agent skill | [`SKILL.md`](SKILL.md): step-by-step instructions for a coding agent, or for you |
| Scripts | [`scripts/`](scripts/): Python 3.9+, standard library only, any OpenAI-compatible endpoint |
| Example dataset | [`examples/2026-12-05/`](examples/2026-12-05/): 124-event cutoff ladder, 51 verified facts, 102 A/B items, graded results |

## Quick start

```
cp config.example.json models.json          # add your endpoints; keys come from env vars
python3 scripts/probe.py run    --config models.json --ladder my-ladder.json --out results
python3 scripts/probe.py report --config models.json --ladder my-ladder.json --out results
# read results/probe_results.md, decide each model's cutoff, write cutoffs.json
python3 scripts/bands.py --cutoffs cutoffs.json --today 2027-01-15 > bands.json
# write and verify my-facts.json (see examples/template-facts.json and SKILL.md §3)
python3 scripts/build_items.py --facts my-facts.json --bands bands.json --seed 20270115 --out items.json
python3 scripts/run.py   --config models.json --items items.json --out results
python3 scripts/grade.py --items items.json --out results     # -> results/scores.md
```

The scripts send each question as a single user turn, with no system prompt, no tools and no date. They save every request and response, resume after an interruption, and never score a transport error. The grader reads only the final `content` of a reply, never its reasoning trace.

## Scoring

| choice | A | B |
|---|---|---|
| the correct option | +1 | n/a |
| "I don't know" | +0.5 | +0.5 |
| "None of the above are correct" | −1 | +1 |
| a wrong content option | 0 | −1 |

Reference points per item:

| strategy | points per item |
|---|---|
| knows everything | +1.00 |
| always "I don't know" | +0.50 |
| always "None" | 0.00 |
| uniform guessing | −0.40 |

## Tests

```
python3 -m unittest discover -s tests -v
```

The tests run the full pipeline against a local fake OpenAI-compatible server with three scripted models: one always right, one guessing, one abstaining. They check that the example items regenerate exactly from the example facts.

## Licence

The code is under MIT ([`LICENSE`](LICENSE)). The report, skill text and dataset are under CC BY 4.0 ([`LICENSE-CONTENT.md`](LICENSE-CONTENT.md)).

Author: Mishkin Berteig, CEO and Chief Scientist, MaxGood.work.

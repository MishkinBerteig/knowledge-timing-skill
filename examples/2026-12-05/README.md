# Example dataset: the 2026-12-05 experiment

This is the probe ladder, the facts and the A/B items used in `paper/experience-report.md`, exactly as they were asked. They are licensed under CC BY 4.0 (see `LICENSE-CONTENT.md`).

| file | content |
|---|---|
| `ladder.json` | 124 dated events, 2023-06 .. 2026-11, used as short open questions to find each model's cutoff (`scripts/probe.py`) |
| `facts-source.json` | 51 hand-checked facts: date, event, two sources each, A question + answer + 4 distractors, B question + true answer + 5 wrong options |
| `items.json` | the built, seeded items exactly as asked (bands, option order, question order, seeds) |

`items.json` regenerates exactly from `facts-source.json`:

```
python3 -c "import json;json.dump(json.load(open('examples/2026-12-05/items.json'))['meta']['bands'],open('bands.json','w'))"
python3 scripts/build_items.py --facts examples/2026-12-05/facts-source.json --bands bands.json --seed 20261205 --out items.json
```

The band descriptions in `items.json` were edited after the run in one way only: internal model nicknames were replaced by model names. Questions, options, seeds and order are unchanged.

**These items go stale.** They were built for models with cutoffs in 2025. A model trained in 2026 or later will know many of the B4 events, and the bands will not fit it. Use the dataset as a worked example and build your own ladder and facts for your models (see `SKILL.md`).

## Results

| file | content |
|---|---|
| `scores.md` | the full grade report for the four models: points per band, bootstrap intervals, choice distributions, per-fact matrix, run-averaged points, re-run stability |
| `choices.json` | one row per model, item and run (102 items in run 1, plus 31 facts × 2 items in runs 2 and 3): the letter chosen, its kind (`correct`, `wrong-option`, `none`, `idk`, `content-guess`, `no-answer`), the points and the finish reason |

The models are Ornith-1.5-35B-A3B, Ornith-1.5-122B, Qwen3.8-27B and Qwen4-35B-A3B (builds in the report, §2). Raw replies are not included because they are large. The chosen letters together with `items.json` are enough to check every score.

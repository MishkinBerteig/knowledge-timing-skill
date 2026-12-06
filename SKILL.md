---
name: knowledge-timing
description: Measure and compare what several LLMs know about dated real-world events. Empirically estimates each model's training cutoff from a ladder of dated events, builds time bands between the cutoffs, writes verified A/B multiple-choice question pairs (A has the right answer; B, about the same event, has none), and scores them with anti-guess points that reward "I don't know" and penalise "confident" guesses. Use when someone wants to know a model's real knowledge cutoff, to compare models' recent world knowledge, or to measure whether models guess or abstain. Works with any OpenAI-compatible endpoint.
---

# Historical event knowledge differentiation (question pairs + anti-guess scoring)

Use this skill to tell several LLMs apart by **which dated events they know** and **whether they guess when they don't**. The full rationale and a worked example are in `paper/experience-report.md`. The scripts in `scripts/` need Python 3.9+ and the standard library only.

The user decides which models are tested and signs off on every fact. You do the legwork.

## 0. Configure the models

Copy `config.example.json` to e.g. `models.json` and give every model:

- a short `label`, used as the results folder name;
- its `base_url`, ending in `/v1`;
- the served `model` id;
- `api_key_env`, the **name** of an environment variable that holds the key (never the key itself);
- `concurrency`;
- the maker's recommended `sampling` settings.

Do not commit `models.json` if it names private hosts.

Rules that keep the measurement clean:

- Use no system prompt, no tools and **no current date** in any request. The scripts already do this; do not add a date "for context".
- Call each model's server as directly as possible. A gateway that injects a system prompt or a date invalidates the measurement.
- Make `max_tokens` large for reasoning models. A small budget is spent on thinking, and an empty answer then looks like ignorance.

## 1. Measure each model's cutoff (do not trust cards or release dates)

1. Write a ladder: `[{qid, date, q, accept: [keywords]}]`. Use short open questions about dated, verifiable events, at least 2 a month, denser (3–6 a month) around the expected cutoffs, and running up to the last full month. `examples/2026-12-05/ladder.json` shows the format, but its events stop at 2026-11, so extend or replace it for newer models.
2. Run the ladder and write the report:
   - `python3 scripts/probe.py run --config models.json --ladder ladder.json --out results`
   - `python3 scripts/probe.py report --config models.json --ladder ladder.json --out results`
3. **Read every WRONG and IDK reply** listed in `results/probe_results.md`. Put grading corrections in an overrides file (`{"label/qid": "CORRECT"}`) and run the report again.
4. For each model, the cutoff is the last month before correct answers drop off and stay low. Classify every isolated late hit as one of two kinds:
   - **guessable**: a favourite, a rumoured name, an obvious venue, or a fact announced before the event;
   - **not guessable**: an exact score, an unexpected name.

   Only the second kind is evidence of later data. Record the reasoning in a `cutoffs.md`.
5. Show the user the per-quarter table and your proposed cutoffs, and get agreement before going on.

## 2. Bands

Write `cutoffs.json` as `{"label": "YYYY-MM", ...}`, then run:

```
python3 scripts/bands.py --cutoffs cutoffs.json --today YYYY-MM-DD > bands.json
```

This produces:

- **B0**: `--pre` months before the earliest cutoff (everyone should know);
- **one band between each pair of successive distinct cutoffs**;
- **edge-before and edge-after bands** (`--edge` months each) when several models share a cutoff;
- **a buffer** of `--buffer` months after the latest cutoff, which is excluded;
- **a final band after every cutoff** (nobody can know).

Adjust the band edges by hand if the probe evidence calls for it.

## 3. Facts (this is most of the work)

At least 8 facts per band; 10–12 is better. Each fact must be:

- **a dated event** with an unambiguous, short answer, about public figures or organisations only;
- **checked against two independent sources**, such as an encyclopedia plus a news or official source. Store the URLs and what each one supports;
- **not knowable in advance.** Drop facts whose answer was announced before their date, such as crews, names or nominees chosen ahead of time, or re-date them to the announcement;
- **free of moving numbers** (death tolls, market values) and contested claims;
- **mixed in domain.** Avoid an all-sports set.

For each fact write:

- **A**: a question, the answer, and 4 plausible false answers. For a final or a contest, the runner-up must be among them, so knowing only the match-up does not give the answer away.
- **B**: a **second question about the same event**, its true answer (recorded, never shown) and 5 plausible false answers.

Write the questions in your own words. Do not copy text from sources, and never use items from gated benchmarks. `examples/template-facts.json` shows the schema. Ask the user to review the fact list before building the items.

```
python3 scripts/build_items.py --facts facts.json --bands bands.json --seed YYYYMMDD --out items.json
```

The builder refuses to write the items if:

- an item has the wrong number of options or a duplicate option;
- a B item shows its true answer;
- a fact has fewer than two sources;
- a band is too thin.

Options and question order are shuffled with recorded seeds.

## 4. Run

```
python3 scripts/run.py --config models.json --items items.json --out results --run 1
```

The run resumes after an interruption, and transport errors are retried, never scored. To check stability, re-ask the facts that separate models with `--run 2 --facts F07,F13` and then `--run 3`.

## 5. Score and report

```
python3 scripts/grade.py --items items.json --out results
```

Points per item:

| choice | A | B |
|---|---|---|
| the correct option | +1 | n/a |
| "I don't know" | +0.5 | +0.5 |
| "None of the above" | −1 | +1 |
| a wrong content option | 0 | −1 |
| no answer | 0 | 0 |

Models are compared only on the items that every model answered. `results/scores.md` holds:

- points per band;
- A and B means;
- bootstrap 95% intervals and pairwise differences;
- choice distributions, which show how often each model abstains or guesses;
- per-fact verdicts (KNOWN only when A and B are both right);
- re-run stability.

When reporting, always state:

- the number of facts per band;
- that runs are single samples at the given temperature, unless they were repeated;
- the exact model builds and quantisations;
- that differences whose bootstrap intervals include 0 are not established.

The reference points per item are:

| strategy | points per item |
|---|---|
| knows everything | +1.00 |
| always "I don't know" | +0.50 |
| always "None" | 0.00 |
| uniform guessing among content options | −0.40 |

Compare each model with the +0.50 abstention baseline.

## Tests

`python3 -m unittest discover -s tests` runs the whole pipeline against a local fake server.

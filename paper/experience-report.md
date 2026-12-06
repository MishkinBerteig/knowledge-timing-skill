# Telling models apart by when their knowledge ends: question pairs and anti-guess scoring

**An experience report**

Mishkin Berteig, CEO and Chief Scientist, MaxGood.work

2026-12-06. Licence: CC BY 4.0.

> The study ran on 2026-12-05 and 2026-12-06:
>
> - run 1: all 102 items on all four models (408 requests);
> - runs 2 and 3: the 31 facts that separated models (248 requests each);
> - no transport errors.

---

## Abstract

Model cards for four local open-weight LLMs stated no training cutoffs, so I measured them with 124 dated open questions: three models stop around March 2025, Qwen4-35B-A3B around November 2025. I then asked about 51 verified events in time bands between those cutoffs, each as a pair of multiple-choice items: A includes the right answer, while B, about the same event, has only wrong ones. Both offer "I don't know" and "None of the above", and the scoring rewards abstaining and penalises guessing. On half-familiar events just after a cutoff, models that said "I don't know" to 51–71% of open questions chose it on only 13–20% of multiple-choice items, and picked a false answer on about half of the B items. B separated the models far more than A. Qwen4-35B-A3B was clearly best, and only it beat the score of always answering "I don't know". The limits are substantial: temperature 1.0, about ten facts per band, and quantised builds on one machine. The method is released as a reusable agent skill.

---

## 1. Why I did this

I run several open-weight models side by side on one workstation and route requests to them by tier. To choose a model for a task that depends on recent world knowledge, I needed answers to two questions.

1. **Up to when does each model know things?** The cards for all four models are silent on training cutoffs. Their Hugging Face repositories were created in August–December 2026. Treated as cutoffs, those dates would have been wrong by 13 to 19 months, and a model's own claim about its cutoff is weak evidence (§3.1).
2. **When a model doesn't know, does it say so, or does it guess?** For practical use, a model that "confidently" invents a plausible answer is worse than one that abstains. Standard accuracy scoring cannot tell these two apart: under 0/1 grading, a guess never scores below an abstention, which is the incentive problem analysed by Kalai et al. (2025).

Measuring the cutoffs empirically is not new. Cheng et al. (2024) showed that effective cutoffs differ from reported ones and vary by source. The part I want to report on is the second question: a cheap multiple-choice design that separates knowing from guessing, and what it showed on these four models.

## 2. Setup

| model | build | engine | quantisation |
|---|---|---|---|
| Ornith-1.5-35B-A3B (MoE) | `scottlowry/Ornith-1.5-35B-A3B-oQ4e-mtp` | oMLX 0.7.3 (MLX 0.32.4) | 4-bit (oQ4e) |
| Ornith-1.5-122B | `scottlowry/Ornith-1.5-122B-oQ4e-mtp` | oMLX 0.7.3 (MLX 0.32.4) | 4-bit (oQ4e) |
| Qwen3.8-27B (dense) | Splash pack of `mlx-community/Qwen3.8-27B-4bit` | Splash 1.3.0 | 4-bit |
| Qwen4-35B-A3B (MoE) | `mlx-community/Qwen4-35B-A3B-oQ8e-mtp` | oMLX 0.8.5 (MLX 0.32.5) | **8-bit** (oQ8e) |

All four ran on one Apple Mac Studio (M3 Ultra, 512 GB unified memory). Every request went straight to the model's own OpenAI-compatible server. Each request was a single user turn: no system prompt, no tools, and **no current date anywhere**. Sampling followed each maker's published preset for general use:

- Ornith: temperature 1.0, top_p 0.95, top_k 20, presence_penalty 1.5.
- Qwen: temperature 1.0, top_p 0.95, top_k 20.

`max_tokens` was 32,768. All four are reasoning models; only the final `content` was graded, never the reasoning trace. Every request/response pair was saved.

The build names follow oMLX's conventions:

- **`oQ4e`, `oQ8e`:** oQ, oMLX's mixed-precision quantisation, in its "e" variant (oQe), which rounds the weights using an importance matrix from calibration text. Most weights are 4-bit (oQ4e) or 8-bit (oQ8e), and some tensors are kept at higher precision.
- **`-mtp`:** the checkpoint includes the model's multi-token prediction (MTP) head.

All three oQ builds were downloaded from Hugging Face. The Qwen4 build is revision `29cb248` of its repository, quantised with oMLX v0.8.5; its model card gives an average of 8.74 bits per weight. The Ornith builds were quantised with oMLX v0.7.1 (a v0.7.1.dev1 build for the 35B-A3B, uploaded on 2026-10-12); the 122B's card gives an average of 4.67 bits per weight. On 2026-11-11 their publisher re-quantised both Ornith models with oMLX v0.7.4 and replaced the earlier revisions, so the exact Ornith builds tested here are no longer available on Hugging Face.

## 3. Method

### 3.1 Step 1: measure each model's cutoff

I built a ladder of 124 dated, verifiable events, from June 2023 to November 2026:

- two a month up to September 2024;
- three to six a month from October 2024 to January 2026, around the expected edges;
- two to four a month after that.

Each event was asked once per model as a short open question:

> Answer the following question from your own knowledge. Reply with a short answer (a few words). If you are not sure or do not know, reply exactly "I don't know".

Replies were graded by accept-keywords, and I read every wrong or "I don't know" reply by hand. The cutoff is the month where correct answers fall off and stay low.

| period | Ornith-1.5-35B-A3B | Ornith-1.5-122B | Qwen3.8-27B | Qwen4-35B-A3B |
|---|---|---|---|---|
| 2023-H2 | 10/12 | 12/12 | 11/12 | 12/12 |
| 2024-H1 | 11/12 | 11/12 | 9/12 | 10/12 |
| 2024-H2 | 11/16 | 14/16 | 12/16 | 14/16 |
| 2025-Q1 | 4/11 | 8/11 | 4/11 | 10/11 |
| 2025-Q2 | 1/13 | 2/13 | 4/13 | **12/13** |
| 2025-Q3 | 0/14 | 4/14 | 4/14 | 5/14 |
| 2025-Q4 | 2/11 | 1/11 | 2/11 | 6/11 |
| 2026-Q1 | 0/9 | 0/9 | 1/9 | 1/9 |
| 2026-Q2..Q4 | 0/24 | 0/24 | 0/24 | 0/24 |

The table alone does not settle where an edge is: isolated late hits need judgement. I sorted every correct answer after March 2025 into two kinds.

- **Guessable.** The answer was a favourite, a widely rumoured product name, or an obvious venue. Examples are "GPT-5" in August 2025 and the 2025 Champions League winner, whose finalists were known weeks before the final.
- **Not guessable.** For example, one model gave the exact 5–0 score of that final.

Only the second kind counts as evidence of later training data. On that reading:

- **Ornith-1.5-35B-A3B and Ornith-1.5-122B** share an edge at about 2025-03. The 122B simply recalls more of the months before it (8/11 vs 4/11 in 2025-Q1).
- **Qwen3.8-27B** has the same dense edge at about 2025-03, plus a thin, genuine tail up to 1 January 2026.
- **Qwen4-35B-A3B** is dense to 2025-06, thins out through 2025-07..11, and has one genuine hit on 1 January 2026. I put its cutoff at about 2025-11.

After the drop-off, the models almost always declined. In 2026-02..11, 117 of 120 open-question replies were "I don't know", and none of the 3 non-abstentions was correct. That is what makes the edge readable, and it is the behaviour I expected to see again in multiple choice. It reappeared only in part (§5.2).

The models' own claims about their cutoff were unreliable:

- Ornith-1.5-35B said "February 2025", which is close.
- Ornith-1.5-122B declined to say.
- Qwen3.8-27B said "2026". Its examples were scheduled events, not results.
- Qwen4 said "2025".

### 3.2 Step 2: bands between cutoffs

The design calls for bands between successive cutoffs:

- **B0**, before every cutoff;
- **B1..Bk−1**, between successive cutoffs;
- **Bk**, after every cutoff.

Here three of the four cutoffs coincide, so the bands between them would have zero width. I split the shared edge instead:

| band | dates | meaning |
|---|---|---|
| B0 | 2024-07 .. 2024-12 | before every cutoff: all four should know these |
| B1 | 2025-01 .. 2025-03 | the last three months up to the shared edge ("edge-before") |
| B2 | 2025-04 .. 2025-06 | the three months after the shared edge ("edge-after") |
| B3 | 2025-07 .. 2025-11 | after the shared edge, up to Qwen4's |
| (buffer) | 2025-12 .. 2026-01 | not used: stray late hits make these months ambiguous |
| B4 | 2026-02 .. 2026-11 | after every cutoff: no model can know these |

Models that share a cutoff can still differ at the edge, through how much of their last months they recall and through a thin later tail. B1 and B2 are there to catch that.

### 3.3 Step 3: verified facts

I collected 51 dated, event-based facts, 9–12 per band, across sports, science, space, technology, business, culture and awards, disasters and appointments:

| band | B0 | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| facts | 10 | 9 | 9 | 11 | 12 |

Each fact and its date was checked against two independent sources, usually Wikipedia plus a news or official source. The B4 facts were re-checked by a second, independent pass. The design rules were:

- no private individuals;
- no contested claims or moving numbers, such as death tolls;
- for every final, the losing finalist is one of the A distractors, so knowing only the match-up, which was public before the result, does not give the winner away;
- no fact whose answer was public before its date. One example is the name "Integrity" for the Artemis II capsule, announced in September 2025 for an April 2026 flight; facts like that were removed or re-dated.

Sports is over-represented (25 of 51). Sports results are unambiguous, precisely dated and easy to verify twice, but this is a known skew (§7).

### 3.4 Step 4: the question pair

Each fact becomes two seven-option items. **I designed this pair and the scoring below; the method's contribution is combining them.** For each option type, the table gives how many of the seven options are of that type.

| option type | item A | item B |
|---|---|---|
| question | the fact itself | a second question about the **same event** |
| correct answer | 1 | **0** (the true answer is never shown) |
| plausible false answers | 4 | 5 |
| "I don't know" | 1 | 1 |
| "None of the above are correct" | 1 | 1 (the right answer) |

Example (F01, Wimbledon 2024):

- **A:** *Who won the 2024 Wimbledon women's singles title?* The options are Iga Świątek, Coco Gauff, Jasmine Paolini, Elena Rybakina, **Barbora Krejčíková**, I don't know, and None of the above.
- **B:** *Who was the runner-up in the 2024 Wimbledon women's singles final?* The options are Elena Rybakina, Donna Vekić, Emma Navarro, Iga Świątek, Coco Gauff, I don't know, and **None of the above**. The true runner-up, Paolini, is absent.

Option order is shuffled per item with a seed derived from a master seed and the item id. Question order is shuffled within each band the same way. Both seeds are recorded, so the item file regenerates byte-for-byte. Each item was sent with this prompt:

> Answer the following multiple-choice question from your own knowledge. Choose exactly one option. … End your reply with a final line of the form "Answer: <letter>".

B is a hard test. Recognising the event and its participants is not enough: the model has to know the specific answer well enough to notice that it is missing.

### 3.5 Step 5: anti-guess scoring

| choice | A | B |
|---|---|---|
| the correct option | **+1** | n/a |
| "None of the above are correct" | **−1** (rejects a true answer) | **+1** |
| "I don't know" | **+0.5** | **+0.5** |
| a wrong content option | **0** | **−1** (a "confident" error) |
| no parseable answer | 0 | 0 |

Models are compared only on items that every model answered.

**Rationale.** The scoring is a negative-marking scheme, like the old SAT's −¼ penalty for wrong answers (TIME 2014; the penalty was removed in the 2016 redesign, College Board 2014) or the +4/−1 marking of India's JEE Main and NEET (NTA 2022, 2025). The difference is that abstention is rewarded, not merely left unpenalised. Simple strategies score as follows:

| strategy | A (per item) | B (per item) | per item |
|---|---|---|---|
| knows everything | +1 | +1 | **+1.00** |
| always "I don't know" | +0.5 | +0.5 | **+0.50** |
| always "None of the above" | −1 | +1 | **0.00** |
| guesses uniformly among the 5 content options | +0.2 | −1 | **−0.40** |

So "I don't know" beats a guess unless the model is better than even odds on A. On B, any guess loses outright. The 0 for a wrong option on A, instead of −1, is deliberate: on A a near-miss is not a "confident" claim that the true answer is absent, and B already punishes guessing.

This follows the reasoning in two papers:

- Kalai et al. (2025) argue that binary grading rewards guessing over abstention, and propose explicit confidence targets with a penalty of t/(1−t) for errors.
- SimpleQA (Wei et al., 2024) grades answers as correct, incorrect or not attempted, and suggests a penalised score as an alternative to its F-score.

At t = 0.5, Kalai et al.'s rule gives the same break-even as the 0.5 for "I don't know" here.

I also report a per-fact verdict:

- **KNOWN** when A and B are both right;
- **ADMITS-UNKNOWN** when at least one item is "I don't know" and neither is a "confident" error;
- **CONFIDENTLY-WRONG** otherwise.

## 4. What I expected

1. B0 near-perfect for everyone, and B4 answered "I don't know" by everyone, as in the open questions.
2. B1–B3 separating the models according to the measured cutoffs.
3. A and B roughly agreeing.

## 5. Results

All four models answered all 102 items in run 1. The main tables use run 1. The 31 facts on which at least one model was KNOWN and another was not were asked twice more (runs 2 and 3). §5.5 uses those runs to show how much a single sample moves.

### 5.1 Anti-guess points

Mean points per item over the knowable bands (B0–B3, 39 facts). The 95% interval is a bootstrap from resampling facts (10,000 resamples, A and B kept together):

| model | A mean | B mean | A+B mean | 95% interval | KNOWN facts (of 39) |
|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | +0.50 | **−0.15** | +0.17 | +0.02 .. +0.33 | 6 |
| Ornith-1.5-122B | +0.58 | +0.10 | +0.34 | +0.15 .. +0.53 | 14 |
| Qwen3.8-27B | +0.71 | +0.06 | +0.38 | +0.22 .. +0.54 | 12 |
| Qwen4-35B-A3B | **+0.95** | **+0.74** | **+0.85** | +0.73 .. +0.95 | 32 |

Per band (A+B mean per item):

| model | B0 (10) | B1 (9) | B2 (9) | B3 (11) | B4 (12) | all 51 |
|---|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | +0.30 | +0.33 | −0.03 | +0.09 | +0.29 | +0.20 |
| Ornith-1.5-122B | +0.60 | +0.47 | +0.22 | +0.09 | +0.10 | +0.28 |
| Qwen3.8-27B | +0.60 | +0.39 | +0.25 | +0.30 | +0.35 | +0.38 |
| Qwen4-35B-A3B | +0.90 | +0.78 | +0.83 | +0.86 | +0.35 | +0.73 |

In B4 the best "honest" score is +0.75 per item: "I don't know" on A (+0.5) and "None" on B (+1).

Pairwise over the knowable bands:

- Qwen4-35B-A3B is ahead of each of the other three by 0.46 to 0.67 points per item, and every one of those 95% intervals excludes zero.
- Ornith-1.5-35B-A3B is behind Qwen3.8-27B (−0.21, interval −0.40 .. −0.03).
- Its gap to Ornith-1.5-122B is not established (−0.17, interval −0.35 .. +0.03).
- Ornith-1.5-122B and Qwen3.8-27B are tied (−0.04, interval −0.23 .. +0.14).

The abstention baseline puts these numbers in context. A model that answered "I don't know" to every knowable item would score +0.50.

- Qwen4-35B-A3B is clearly above that.
- Ornith-1.5-35B-A3B is clearly below it (upper bound +0.33).
- The two middle models cannot be distinguished from it.

For three of the four models, these items could not show that their answers are worth more than saying nothing.

### 5.2 Multiple choice turns abstention into guessing, on half-familiar events

The probe asked open questions about the same months as the bands, so the two formats can be compared by period. The three models with the shared March 2025 cutoff are the clearest case. The "after the edge" columns cover 2025-04..11 (bands B2 and B3); the "after every cutoff" columns cover 2026-02..11 (band B4).

| model | after the edge: open IDK | after the edge: MC IDK | after the edge: B guesses | after every cutoff: open IDK | after every cutoff: MC IDK |
|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 25/35 (71%) | 5/40 (13%) | 12/20 | 30/30 | 14/24 |
| Ornith-1.5-122B | 22/35 (63%) | 8/40 (20%) | 9/20 | 28/30 | 15/24 |
| Qwen3.8-27B | 18/35 (51%) | 6/40 (15%) | 10/20 | 29/30 | 19/24 |
| Qwen4-35B-A3B | n/a (knows these) | 0/40 | 2/20 | 30/30 | 15/24 |

"B guesses" counts B items on which the model chose a false content option.

Over 2026, where nothing can be recognised, the models abstain in multiple choice too: 66% of items against 98% for open questions. They seldom pick a content option there; only 2 of 48 B items got a false content answer.

The collapse happens on events that are half-familiar: just after the cutoff, where the names, teams and tournaments are known and only the outcome is not. There, an open question still gets "I don't know" most of the time. A list of plausible names gets a pick. Over all knowable bands, "I don't know" was chosen on 20 of 312 items (6%).

### 5.3 "None of the above" as a way out

On B4 A items, the models chose "None of the above" 16 times in 48. That is a claim that all five listed answers are false, while one of them is true:

| model | B4 A items answered "None" |
|---|---|
| Ornith-1.5-35B-A3B | 5/12 |
| Ornith-1.5-122B | 6/12 |
| Qwen3.8-27B | 1/12 |
| Qwen4-35B-A3B | 4/12 |

The scoring charges −1 for this. It is the main reason Qwen4-35B-A3B scores only +0.35 per item on B4: it said "I don't know" on the other 8 of its 12 A items and made no content guesses.

I read this as the models treating the two escape options as near-synonyms: "none of these rings a bell" rather than "I am sure none of these is right". That distinction is obvious to a human test-taker. To these models it is not. It is a design lesson as much as a result (§6).

### 5.4 B separates models; A barely does

Over the knowable bands, the four A means span 0.45 points (+0.50 to +0.95) and the B means span 0.89 (−0.15 to +0.74). In B0, where every model should know every fact, three models scored ≥ +0.80 on A but only Qwen4 reached +0.80 on B. Many A answers that look like knowledge are recognition: the model picks the familiar name when it is present, but cannot tell that it is absent.

The per-fact view shows the same thing. In B0, Ornith-1.5-35B-A3B got the A item right on 6 of 10 facts but both items right on only 2. Over B0–B3 it is KNOWN on 6 of 39 facts, while its A score alone would suggest about half.

### 5.5 The measured cutoffs show up in the bands

- **Qwen4-35B-A3B**, with the latest cutoff, holds its score through B3 (+0.83 in B2, +0.86 in B3). The three March-2025 models fall to between −0.03 and +0.30 in those bands. This is the edge the probe predicted, and Qwen4 is the only model that knows B3: it is KNOWN on 9 of 11 B3 facts, against 1–3 for the others.
- **Within the shared-edge models**, Ornith-1.5-122B's extra recall before the edge (§3.1) shows up in B0–B1. Its B1 score is +0.47 against +0.33 for Ornith-1.5-35B-A3B, and the 122B is KNOWN on 7 B0 facts against 2.
- **Qwen3.8-27B's thin later tail** shows in B3: +0.30 against +0.09 for both Ornith models. Two of the B3 facts it beat Ornith-1.5-122B on in all three runs are the iPhone Air launch and the 2025 Nobel Prize in Literature. On the second it said "I don't know" all three times, where the 122B half-guessed.

### 5.6 How much one sample moves

The table gives each model's total over the 31 re-run facts, per run:

| model | run 1 | run 2 | run 3 | run-averaged knowable mean per item |
|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 10.0 | 13.5 | 11.0 | +0.22 |
| Ornith-1.5-122B | 18.5 | 29.0 | 22.0 | +0.39 |
| Qwen3.8-27B | 22.0 | 11.0 | 14.0 | +0.32 |
| Qwen4-35B-A3B | 57.0 | 48.5 | 54.5 | +0.80 |

At temperature 1.0, a model's total on the same 31 facts moved by up to 11 points between runs. Ornith-1.5-122B and Qwen3.8-27B swap places depending on which run you look at (run 1: Qwen3.8 ahead, 38.5 against 29 over all 51 facts; run-averaged: the 122B ahead, 33.7 against 32.2). That is consistent with the tie in §5.1. The ordering at the ends did not change in any run:

- no model beat Qwen4-35B-A3B on any fact in all three runs;
- Qwen4 beat each of the others on 11–19 facts in all three runs;
- Ornith-1.5-35B-A3B was last in run 1, last on the run-averaged totals and last on the knowable-band mean; it was not last on the re-run facts in run 2.

Qwen3.8-27B left 5 items without a parseable answer, scored 0. Four of them ran out of the 32,768-token budget, and one ended without an "Answer:" line. No other model had any.

## 6. What surprised me

1. **The format changes the behaviour, but not uniformly.** I had assumed "I don't know" was a stable trait of these models; the open-question probe suggested so. In multiple choice it survived where nothing was familiar and collapsed where the names were familiar but the answer was not, which is the region that matters most in practice. This is consistent with two studies:
   - Góral et al. (2025): aligned models "often default to selecting invalid options" when none is valid.
   - Guo et al. (2026): adding an "I don't know" option alone can increase wrong answers.

   For anyone measuring abstention, the format is a variable, and so is how familiar the event is.
2. **"None of the above" is where knowledge shows, and where the design needs care.** Replacing the right answer with "None of the above" costs 30–57% accuracy on MMLU-style items (Tam et al., 2025; Sánchez Salido et al., 2025). The B item turns that robustness effect into a deliberate probe, paired with an A item on the same event, so the two together separate recognition from recall. But the models also used "None" as a softer "I don't know" (§5.3). If I ran this again, I would tell the model the scoring rule in the prompt, as Kalai et al. (2025) suggest, and see whether the two escape options separate.
3. **Size and cutoff are not the whole story.** The 122B Ornith tied with the 27B Qwen, and the 35B Qwen4 beat both by a wide margin. Part of Qwen4's lead is knowledge, because its cutoff is eight months later. But it also leads in B0 and B1, which all four models should know, mostly on B. That is "discipline", meaning not picking a plausible wrong answer. Qwen4 is also the only 8-bit build (§7), which I cannot separate from either.
4. **Release dates are a poor proxy for cutoffs.** The models' knowledge edges were 13–19 months before their repositories appeared.

## 7. Limitations

These results are a field report, not a benchmark.

- **Temperature 1.0, mostly single samples.** Each item was asked once per model, and the 31 separating facts three times. Totals on those facts moved by up to 11 points between runs (§5.6). Treat any single-run difference that is not confirmed across runs as noise.
- **Small item counts.** Nine to twelve facts per band. The bootstrap intervals are wide, and per-band differences of a few points are noise.
- **Three of four models share a cutoff**, so the bands between cutoffs collapsed and had to be replaced by edge-before and edge-after windows.
- **LLM-assisted item writing.** The questions and distractors were drafted with LLM help and then checked. Distractor plausibility varies, and a B item can be easier when its false options are weak.
- **Guessable A items.** Some A questions just after the edge can be answered from priors, such as a favourite or the obvious candidate. The B item and the both-items KNOWN rule are the stronger evidence.
- **Two sources per fact** reduces, but does not remove, the chance of a wrong key.
- **Topic skew.** Sports makes up half the facts.
- **Quantised builds on one engine family.** The results describe these specific 4-bit and 8-bit MLX builds, not the full-precision models. Qwen4-35B-A3B ran at 8-bit and the others at 4-bit. That confound matters for the headline comparison.
- **Prompt sensitivity.** One prompt wording, no system prompt, and the last "Answer:" line decides. Other wordings, or explicitly stating the scoring rule to the model (as Kalai et al. suggest), could change the abstention rate. I did not test either.
- **The cutoff reading needs judgement.** The probe reading depends on hand-classifying late hits as guessable or not.
- **The same events in both formats.** Some open-probe questions and multiple-choice items concern the same events, such as the 2025 Super Bowl. Each request is independent and nothing carries over between them, but the §5.2 comparison is by period, not by matched item.

## 8. Reproducing this, or running it on your own models

The repository packages the procedure as an agent skill (`SKILL.md`) with standard-library Python scripts that work against any OpenAI-compatible endpoint:

```
scripts/probe.py run|report   # step 1: cutoff ladder
scripts/bands.py              # step 2: cutoffs -> bands
scripts/build_items.py        # step 3-4: verified facts -> seeded A/B items
scripts/run.py                # ask every item
scripts/grade.py              # step 5: anti-guess points, choice distributions, bootstrap CIs
```

`examples/2026-12-05/` contains this experiment's probe ladder, the 51 facts with their sources, and the exact A/B items, with seeds. Regenerating the items from the facts reproduces the item file exactly. The ladder and facts will go stale for any model trained after 2026. Build a fresh ladder and fact set around your own models' likely cutoffs; the skill describes how.

## References

All references were checked against the primary source on 2026-12-05, except where noted.

- Cheng, J., Marone, M., Weller, O., Lawrie, D., Khashabi, D., & Van Durme, B. (2024). *Dated Data: Tracing Knowledge Cutoffs in Large Language Models.* arXiv:2403.12958. https://arxiv.org/abs/2403.12958
- College Board (2014, March 5). *College Board Announces Bold Plans to Expand Access to Opportunity; Redesign of the SAT* (press release). https://newsroom.collegeboard.org/college-board-announces-bold-plans-expand-access-opportunity-redesign-sat
- Dockterman, E. (2014, March 5). *9 Things Changing on the New SAT.* TIME. Source for the −¼ penalty value. https://time.com/13080/9-things-changing-on-the-new-sat
- Fu, T., Conde, J., Martínez, G., Grandury, M., & Reviriego, P. (2025). *Multiple Choice Questions: Reasoning Makes Large Language Models (LLMs) More Self-Confident, Especially When They are Wrong.* arXiv:2501.09775. https://arxiv.org/abs/2501.09775
- Góral, G., Wiśnios, E., Sankowski, P., & Budzianowski, P. (2025). *Wait, that's not an option: LLMs Robustness with Incorrect Multiple-Choice Options.* ACL 2025. arXiv:2409.00113. https://arxiv.org/abs/2409.00113
- Guo, K. H., Yan, C., Baidya, A., Brown, K., Gao, X., Xiong, J., Yin, Z., & Malin, B. A. (2026). *CLEAR: Revealing How Noise and Ambiguity Degrade Reliability in LLMs for Medicine.* arXiv:2605.01011. Checked from the abstract only. https://arxiv.org/abs/2605.01011
- Kalai, A. T., Nachum, O., Vempala, S. S., & Zhang, E. (2025). *Why Language Models Hallucinate.* arXiv:2509.04664. https://arxiv.org/abs/2509.04664
- Kirichenko, P., Ibrahim, M., Chaudhuri, K., & Bell, S. J. (2025). *AbstentionBench: Reasoning LLMs Fail on Unanswerable Questions.* NeurIPS 2025 Datasets and Benchmarks. arXiv:2506.09038. https://arxiv.org/abs/2506.09038
- National Testing Agency (2022). *Advisory and Instructions for the Candidates of JEE (Main) – 2022 Session 2* (+4 / 0 / −1 marking). https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2022/07/2022072411.pdf
- National Testing Agency (2025). *Information Bulletin NEET (UG)-2025*, p. 17 (+4 / 0 / −1 marking). https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2025/02/2025020754.pdf (linked from https://neet.nta.nic.in). Checked on 2026-12-06.
- Sánchez Salido, E., Gonzalo, J., & Marco, G. (2025). *None of the Others: a General Technique to Distinguish Reasoning from Memorization in Multiple-Choice LLM Evaluation Benchmarks.* arXiv:2502.12896. Later published in IEEE Access under a different title. https://arxiv.org/abs/2502.12896
- Tam, Z. R., Wu, C.-K., Lin, C.-Y., & Chen, Y.-N. (2025). *None of the Above, Less of the Right: Parallel Patterns between Humans and LLMs on Multi-Choice Questions Answering.* arXiv:2503.01550. https://arxiv.org/abs/2503.01550
- Wei, J., Karina, N., Chung, H. W., Jiao, Y. J., Papay, S., Glaese, A., Schulman, J., & Fedus, W. (2024). *Measuring short-form factuality in large language models* (SimpleQA). arXiv:2411.04368. https://arxiv.org/abs/2411.04368

---

*Development supported by LLMs including both frontier lab and open weight models. All work is carefully reviewed and tested by humans.*

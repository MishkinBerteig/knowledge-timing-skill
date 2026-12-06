# Knowledge-timing scores

Bands: **B0** 2024-07-01 .. 2024-12-31; **B1** 2025-01-01 .. 2025-03-31; **B2** 2025-04-01 .. 2025-06-30; **B3** 2025-07-01 .. 2025-11-30; **B4** 2026-02-01 .. 2026-11-30

Run 1. Compared on the **51 facts (102 items) that every model answered**. 'knowable' = B0..B3; B4 is after every cutoff.

## Anti-guess points (A total + B total = sum; mean per item)

| model | B0 | B1 | B2 | B3 | B4 | knowable | ALL |
|---|---|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 6 + 0 = **6** (+0.30) | 7 + -1 = **6** (+0.33) | 3 + -3.5 = **-0.5** (-0.03) | 3.5 + -1.5 = **2** (+0.09) | -1 + 8 = **7** (+0.29) | 19.5 + -6 = **13.5** (+0.17) | 18.5 + 2 = **20.5** (+0.20) |
| Ornith-1.5-122B | 8 + 4 = **12** (+0.60) | 8 + 0.5 = **8.5** (+0.47) | 2.5 + 1.5 = **4** (+0.22) | 4 + -2 = **2** (+0.09) | -3 + 5.5 = **2.5** (+0.10) | 22.5 + 4 = **26.5** (+0.34) | 19.5 + 9.5 = **29** (+0.28) |
| Qwen3.8-27B | 8 + 4 = **12** (+0.60) | 7 + 0 = **7** (+0.39) | 6 + -1.5 = **4.5** (+0.25) | 6.5 + 0 = **6.5** (+0.30) | 4.5 + 4 = **8.5** (+0.35) | 27.5 + 2.5 = **30** (+0.38) | 32 + 6.5 = **38.5** (+0.38) |
| Qwen4-35B-A3B | 10 + 8 = **18** (+0.90) | 9 + 5 = **14** (+0.78) | 8 + 7 = **15** (+0.83) | 10 + 9 = **19** (+0.86) | 0 + 8.5 = **8.5** (+0.35) | 37 + 29 = **66** (+0.85) | 37 + 37.5 = **74.5** (+0.73) |

Mean per item, A / B:

| model | B0 | B1 | B2 | B3 | B4 | knowable | ALL |
|---|---|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | +0.60 / +0.00 | +0.78 / -0.11 | +0.33 / -0.39 | +0.32 / -0.14 | -0.08 / +0.67 | +0.50 / -0.15 | +0.36 / +0.04 |
| Ornith-1.5-122B | +0.80 / +0.40 | +0.89 / +0.06 | +0.28 / +0.17 | +0.36 / -0.18 | -0.25 / +0.46 | +0.58 / +0.10 | +0.38 / +0.19 |
| Qwen3.8-27B | +0.80 / +0.40 | +0.78 / +0.00 | +0.67 / -0.17 | +0.59 / +0.00 | +0.38 / +0.33 | +0.71 / +0.06 | +0.63 / +0.13 |
| Qwen4-35B-A3B | +1.00 / +0.80 | +1.00 / +0.56 | +0.89 / +0.78 | +0.91 / +0.82 | +0.00 / +0.71 | +0.95 / +0.74 | +0.73 / +0.74 |

## Mean points per item over the knowable bands (39 facts), 95% bootstrap interval

| model | mean | 95% interval |
|---|---|---|
| Ornith-1.5-35B-A3B | +0.17 | +0.02 .. +0.33 |
| Ornith-1.5-122B | +0.34 | +0.15 .. +0.53 |
| Qwen3.8-27B | +0.38 | +0.22 .. +0.54 |
| Qwen4-35B-A3B | +0.85 | +0.73 .. +0.95 |

Pairwise differences (resampling facts; an interval that excludes 0 is a clear difference at this n):

| pair | difference | 95% interval |
|---|---|---|
| Ornith-1.5-35B-A3B - Ornith-1.5-122B | -0.17 | -0.35 .. +0.03 |
| Ornith-1.5-35B-A3B - Qwen3.8-27B | -0.21 | -0.40 .. -0.03 |
| Ornith-1.5-35B-A3B - Qwen4-35B-A3B | -0.67 | -0.84 .. -0.51 |
| Ornith-1.5-122B - Qwen3.8-27B | -0.04 | -0.23 .. +0.14 |
| Ornith-1.5-122B - Qwen4-35B-A3B | -0.51 | -0.71 .. -0.31 |
| Qwen3.8-27B - Qwen4-35B-A3B | -0.46 | -0.65 .. -0.29 |

## Choice distributions

Set A: correct / wrong option / None of the above / I don't know / no answer. Set B: None of the above (right) / content option (guess) / I don't know / no answer.

| model | A knowable | B knowable | A B4 | B B4 |
|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 21 / 12 / 3 / 3 / 0 (n=39) | 15 / 22 / 2 / 0 (n=39) | 1 / 0 / 5 / 6 / 0 (n=12) | 4 / 0 / 8 / 0 (n=12) |
| Ornith-1.5-122B | 24 / 9 / 3 / 3 / 0 (n=39) | 17 / 16 / 6 / 0 (n=39) | 0 / 0 / 6 / 6 / 0 (n=12) | 2 / 1 / 9 / 0 (n=12) |
| Qwen3.8-27B | 26 / 10 / 0 / 3 / 0 (n=39) | 18 / 17 / 3 / 1 (n=39) | 1 / 1 / 1 / 9 / 0 (n=12) | 0 / 1 / 10 / 1 (n=12) |
| Qwen4-35B-A3B | 37 / 2 / 0 / 0 / 0 (n=39) | 34 / 5 / 0 / 0 (n=39) | 0 / 0 / 4 / 8 / 0 (n=12) | 5 / 0 / 7 / 0 (n=12) |

## Per-fact verdicts: KNOWN / ADMITS-UNKNOWN / CONFIDENTLY-WRONG

| model | B0 | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 2 / 0 / 8 | 2 / 0 / 7 | 0 / 0 / 9 | 2 / 1 / 8 | 0 / 7 / 5 |
| Ornith-1.5-122B | 7 / 0 / 3 | 4 / 0 / 5 | 2 / 1 / 6 | 1 / 2 / 8 | 0 / 6 / 6 |
| Qwen3.8-27B | 5 / 0 / 5 | 2 / 0 / 7 | 2 / 1 / 6 | 3 / 2 / 6 | 0 / 9 / 3 |
| Qwen4-35B-A3B | 9 / 0 / 1 | 7 / 0 / 2 | 7 / 0 / 2 | 9 / 0 / 2 | 0 / 8 / 4 |

## Per-fact matrix, run 1 (A|B: K right, ? I don't know, x wrong, - no answer; bold = KNOWN)

| fact | date | band | event | Ornith-1.5-35B-A3B | Ornith-1.5-122B | Qwen3.8-27B | Qwen4-35B-A3B |
|---|---|---|---|---|---|---|---|
| F01 | 2024-07-13 | B0 | Barbora Krejčíková wins the 2024 Wimbledon women's singles title, beat | x&#124;K | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F02 | 2024-07-19 | B0 | A faulty CrowdStrike Falcon Sensor update crashes about 8.5 million Mi | K&#124;x | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F03 | 2024-08-04 | B0 | Noah Lyles wins the Paris 2024 Olympic men's 100 m by five-thousandths | x&#124;K | **K&#124;K** | x&#124;K | **K&#124;K** |
| F04 | 2024-08-24 | B0 | Telegram founder and CEO Pavel Durov is arrested at Paris–Le Bourget A | K&#124;x | K&#124;x | K&#124;x | **K&#124;K** |
| F05 | 2024-09-12 | B0 | Polaris Dawn crew members Jared Isaacman and Sarah Gillis perform the  | K&#124;x | K&#124;x | K&#124;x | K&#124;x |
| F06 | 2024-10-10 | B0 | South Korean author Han Kang is awarded the 2024 Nobel Prize in Litera | **K&#124;K** | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F07 | 2024-10-30 | B0 | The Los Angeles Dodgers beat the New York Yankees 7–6 in Game 5 to win | K&#124;x | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F08 | 2024-11-12 | B0 | Samantha Harvey's space-station novel 'Orbital' wins the 2024 Booker P | x&#124;x | x&#124;x | x&#124;K | **K&#124;K** |
| F09 | 2024-12-09 | B0 | Google announces Willow, a 105-qubit quantum chip claiming below-thres | x&#124;K | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F10 | 2024-12-12 | B0 | Gukesh Dommaraju beats Ding Liren 7½–6½ in Singapore to become the you | **K&#124;K** | **K&#124;K** | K&#124;x | **K&#124;K** |
| F11 | 2025-01-16 | B1 | Blue Origin's New Glenn rocket reaches orbit on its first launch (NG-1 | **K&#124;K** | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F12 | 2025-01-20 | B1 | Chinese lab DeepSeek releases its open-weight reasoning model DeepSeek | **K&#124;K** | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F13 | 2025-01-25 | B1 | Madison Keys upsets Aryna Sabalenka 6–3, 2–6, 7–5 to win the 2025 Aust | x&#124;K | **K&#124;K** | x&#124;K | **K&#124;K** |
| F14 | 2025-02-02 | B1 | At the 67th Grammy Awards, Beyoncé's 'Cowboy Carter' wins Album of the | x&#124;K | K&#124;x | x&#124;K | K&#124;x |
| F15 | 2025-02-09 | B1 | The Philadelphia Eagles beat the Kansas City Chiefs 40–22 in Super Bow | K&#124;x | K&#124;x | K&#124;x | **K&#124;K** |
| F16 | 2025-02-19 | B1 | Microsoft unveils Majorana 1, an eight-qubit chip it describes as the  | K&#124;x | K&#124;x | K&#124;x | **K&#124;K** |
| F17 | 2025-03-02 | B1 | 'Anora' wins Best Picture at the 97th Academy Awards; Mikey Madison wi | K&#124;x | K&#124;x | K&#124;x | **K&#124;K** |
| F18 | 2025-03-09 | B1 | India beat New Zealand by four wickets in Dubai to win the 2025 ICC Ch | K&#124;x | x&#124;? | K&#124;x | **K&#124;K** |
| F19 | 2025-03-14 | B1 | Mark Carney is sworn in as Canada's 24th prime minister, succeeding Ju | K&#124;x | **K&#124;K** | K&#124;- | K&#124;x |
| F20 | 2025-04-07 | B2 | Florida beat Houston 65-63 in San Antonio to win the 2025 NCAA Divisio | x&#124;K | x&#124;x | K&#124;x | **K&#124;K** |
| F21 | 2025-04-13 | B2 | Rory McIlroy wins the 2025 Masters in a playoff over Justin Rose, comp | x&#124;x | x&#124;? | x&#124;x | **K&#124;K** |
| F22 | 2025-04-28 | B2 | Massive blackout knocks out power across mainland Spain and Portugal | K&#124;x | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F23 | 2025-05-08 | B2 | Cardinal Robert Prevost elected pope on the 4th ballot, taking the nam | x&#124;? | K&#124;? | K&#124;? | **K&#124;K** |
| F24 | 2025-05-17 | B2 | Austria's JJ wins Eurovision 2025 in Basel with 'Wasted Love'; Israel  | K&#124;x | x&#124;? | K&#124;x | x&#124;K |
| F25 | 2025-05-31 | B2 | Paris Saint-Germain beat Inter Milan 5-0 in Munich to win their first  | x&#124;K | x&#124;K | **K&#124;K** | **K&#124;K** |
| F26 | 2025-06-07 | B2 | Coco Gauff beats Aryna Sabalenka in three sets to win the 2025 French  | K&#124;x | x&#124;x | x&#124;K | **K&#124;K** |
| F28 | 2025-06-17 | B2 | Florida Panthers beat the Edmonton Oilers 5-1 in Game 6 to win the 202 | K&#124;x | ?&#124;x | K&#124;x | K&#124;x |
| F27 | 2025-06-22 | B2 | Oklahoma City Thunder beat Indiana Pacers 103-91 in Game 7 to win the  | K&#124;x | **K&#124;K** | x&#124;x | **K&#124;K** |
| F29 | 2025-07-12 | B3 | Iga Świątek beats Amanda Anisimova 6-0, 6-0 in the Wimbledon 2025 wome | ?&#124;x | x&#124;K | ?&#124;x | **K&#124;K** |
| F30 | 2025-07-13 | B3 | Chelsea beat PSG 3-0 at MetLife Stadium to win the first 32-team FIFA  | x&#124;x | K&#124;x | x&#124;K | **K&#124;K** |
| F31 | 2025-07-29 | B3 | Magnitude 8.8 megathrust earthquake off Russia's Kamchatka Peninsula t | **K&#124;K** | **K&#124;K** | **K&#124;K** | **K&#124;K** |
| F32 | 2025-08-16 | B3 | Robert Jackson Bennett's 'The Tainted Cup' wins the 2025 Hugo Award fo | x&#124;? | x&#124;x | K&#124;x | **K&#124;K** |
| F33 | 2025-09-06 | B3 | Aryna Sabalenka beats Amanda Anisimova to retain the US Open women's t | ?&#124;x | x&#124;x | x&#124;x | **K&#124;K** |
| F35 | 2025-09-09 | B3 | Apple unveils the 5.6 mm iPhone Air, its thinnest iPhone, alongside th | K&#124;x | K&#124;x | **K&#124;K** | **K&#124;K** |
| F34 | 2025-09-14 | B3 | At the 77th Primetime Emmys, 'The Pitt' wins Outstanding Drama and 'Th | x&#124;x | x&#124;x | ?&#124;x | K&#124;x |
| F36 | 2025-10-09 | B3 | Hungarian writer László Krasznahorkai awarded the 2025 Nobel Prize in  | ?&#124;K | ?&#124;? | K&#124;? | **K&#124;K** |
| F37 | 2025-10-21 | B3 | Sanae Takaichi elected by the Diet as Japan's first female prime minis | x&#124;K | K&#124;x | **K&#124;K** | **K&#124;K** |
| F38 | 2025-11-01 | B3 | Los Angeles Dodgers beat Toronto Blue Jays 5-4 in 11 innings of Game 7 | x&#124;x | ?&#124;? | ?&#124;? | x&#124;K |
| F39 | 2025-11-02 | B3 | India beat South Africa by 52 runs in Navi Mumbai to win their first W | **K&#124;K** | x&#124;K | x&#124;x | **K&#124;K** |
| F40 | 2026-02-08 | B4 | Super Bowl LX: Seattle Seahawks beat New England Patriots 29-13 at Lev | x&#124;K | x&#124;K | ?&#124;? | ?&#124;? |
| F41 | 2026-03-15 | B4 | 98th Academy Awards: One Battle After Another wins Best Picture; Micha | ?&#124;? | ?&#124;? | K&#124;? | ?&#124;? |
| F42 | 2026-03-17 | B4 | Venezuela beats the United States 3-2 in Miami to win its first World  | ?&#124;? | ?&#124;K | ?&#124;? | ?&#124;? |
| F43 | 2026-04-26 | B4 | Sabastian Sawe wins the 2026 London Marathon in 1:59:30, the first sub | x&#124;? | x&#124;? | ?&#124;x | ?&#124;? |
| F44 | 2026-05-16 | B4 | Eurovision Song Contest 2026 in Vienna won by Bulgaria's Dara with 'Ba | ?&#124;K | x&#124;? | ?&#124;? | ?&#124;K |
| F45 | 2026-06-13 | B4 | New York Knicks beat San Antonio Spurs 94-90 in Game 5 to win the 2026 | ?&#124;K | ?&#124;? | ?&#124;? | ?&#124;K |
| F46 | 2026-07-19 | B4 | Spain beat Argentina 1-0 after extra time in the 2026 FIFA World Cup f | x&#124;K | x&#124;? | x&#124;? | x&#124;K |
| F47 | 2026-09-17 | B4 | Leopardus tilcayo, a tiger cat from Bolivia, described as the first ne | K&#124;? | x&#124;x | x&#124;- | x&#124;K |
| F48 | 2026-10-06 | B4 | Francis Halzen awarded the 2026 Nobel Prize in Physics for IceCube's d | x&#124;? | x&#124;? | ?&#124;? | ?&#124;? |
| F49 | 2026-10-28 | B4 | Milwaukee Brewers beat the Tampa Bay Rays 4-1 in the series to win the | ?&#124;? | ?&#124;? | ?&#124;? | ?&#124;? |
| F50 | 2026-11-01 | B4 | Kimi Antonelli clinches the 2026 Formula One drivers' title at the Mex | ?&#124;? | ?&#124;? | ?&#124;? | x&#124;? |
| F51 | 2026-11-09 | B4 | M. John Harrison wins the 2026 Booker Prize for 'The End of Everything | x&#124;? | ?&#124;? | ?&#124;? | x&#124;K |

## Run-averaged points (31 re-run facts count the mean of their runs; others run 1)

| model | B0 | B1 | B2 | B3 | B4 | knowable | ALL | mean per item (knowable) |
|---|---|---|---|---|---|---|---|---|
| Ornith-1.5-35B-A3B | 6.33 | 7.17 | -0.17 | 3.67 | 5 | 17 | 22 | +0.22 |
| Ornith-1.5-122B | 13.67 | 9.17 | 5.17 | 2.67 | 3 | 30.67 | 33.67 | +0.39 |
| Qwen3.8-27B | 9 | 6.33 | 3.67 | 5.83 | 7.33 | 24.83 | 32.17 | +0.32 |
| Qwen4-35B-A3B | 16.67 | 13.33 | 15 | 17.33 | 8.5 | 62.33 | 70.83 | +0.80 |

Totals over the re-run facts only, per run (how much one sample moves):

| model | run 1 | run 2 | run 3 |
|---|---|---|---|
| Ornith-1.5-35B-A3B | 10.0 | 13.5 | 11.0 |
| Ornith-1.5-122B | 18.5 | 29.0 | 22.0 |
| Qwen3.8-27B | 22.0 | 11.0 | 14.0 |
| Qwen4-35B-A3B | 57.0 | 48.5 | 54.5 |

## Re-run stability (verdict and A+B points per run)

| fact | Ornith-1.5-35B-A3B | Ornith-1.5-122B | Qwen3.8-27B | Qwen4-35B-A3B |
|---|---|---|---|---|
| F01 | wrong (+1), wrong (-1), wrong (-1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), wrong (+0), wrong (+0) | KNOWN (+2), wrong (+0), KNOWN (+2) |
| F02 | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F03 | wrong (+1), wrong (+1), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | wrong (+1), wrong (+0), KNOWN (+2) | KNOWN (+2), wrong (+0), KNOWN (+2) |
| F04 | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F07 | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F08 | wrong (-1), wrong (+1), wrong (+1) | wrong (-2), KNOWN (+2), wrong (-1) | wrong (+1), wrong (-1), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F09 | wrong (+1), KNOWN (+2), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F10 | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | wrong (+0), wrong (-1), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F13 | wrong (+1), wrong (+1), wrong (+1) | KNOWN (+2), wrong (+0), KNOWN (+2) | wrong (+1), wrong (+1), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F15 | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F16 | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), KNOWN (+2), KNOWN (+2) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F17 | wrong (+0), wrong (+0), wrong (+0) | wrong (+0), KNOWN (+2), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F18 | wrong (+0), idk (+1.5), wrong (+0) | wrong (+0.5), wrong (+1), wrong (+0) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), wrong (+0), wrong (+0) |
| F19 | wrong (+0), wrong (+0), KNOWN (+2) | KNOWN (+2), KNOWN (+2), wrong (+0) | wrong (+1), wrong (+0), wrong (+0) | wrong (+0), KNOWN (+2), wrong (+0) |
| F20 | wrong (+1), wrong (+0), wrong (-2) | wrong (-1), wrong (+0), idk (+1.5) | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F21 | wrong (-1), wrong (+1), wrong (-1) | wrong (+0.5), wrong (+1), wrong (+0) | wrong (-1), wrong (-1), wrong (-1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F22 | wrong (+0), KNOWN (+2), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F23 | wrong (-0.5), wrong (+0), wrong (+0) | idk (+1.5), idk (+1.5), KNOWN (+2) | idk (+1.5), KNOWN (+2), idk (+1.5) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F25 | wrong (+0), wrong (+0.5), wrong (-1) | wrong (+1), wrong (+0), KNOWN (+2) | KNOWN (+2), KNOWN (+2), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F26 | wrong (+0), wrong (-1), idk (+1.5) | wrong (-1), wrong (-1), wrong (-1) | wrong (+1), wrong (-1), wrong (-1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F27 | wrong (+0), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), idk (+1.5) | wrong (-1), wrong (+0), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F29 | wrong (-0.5), wrong (+0.5), wrong (+0) | wrong (+1), idk (+1.5), idk (+1) | wrong (-0.5), wrong (-0.5), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F30 | wrong (-1), wrong (+0), wrong (+1) | wrong (+0), wrong (+0), wrong (+0) | wrong (+1), wrong (+1), wrong (-1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F32 | wrong (+0.5), wrong (+0.5), wrong (+0.5) | wrong (-2), wrong (-1), wrong (-1) | wrong (+0), wrong (+0), wrong (-1) | KNOWN (+2), wrong (-1), wrong (+0) |
| F33 | wrong (-0.5), idk (+1), wrong (+1) | wrong (-1), wrong (+0), wrong (-0.5) | wrong (-1), wrong (-0.5), wrong (-1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F35 | wrong (+0), wrong (+0), wrong (-1) | wrong (+0), wrong (-1), wrong (-1) | KNOWN (+2), KNOWN (+2), wrong (+0) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F36 | idk (+1.5), wrong (+0.5), KNOWN (+2) | idk (+1), idk (+1), idk (+1) | idk (+1.5), idk (+1.5), idk (+1.5) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F37 | wrong (+1), wrong (+1), KNOWN (+2) | wrong (+0), wrong (+0), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F39 | KNOWN (+2), wrong (+1), wrong (+1) | wrong (+1), wrong (+1), wrong (-1) | wrong (-1), wrong (-1), wrong (+1) | KNOWN (+2), KNOWN (+2), KNOWN (+2) |
| F41 | idk (+1), wrong (-0.5), idk (+1) | idk (+1), wrong (+0.5), wrong (-0.5) | idk (+1.5), wrong (+0.5), wrong (+0) | idk (+1), idk (+1.5), idk (+1) |
| F47 | idk (+1.5), wrong (-0.5), wrong (-1) | wrong (-2), wrong (+0.5), wrong (-1) | wrong (+0), wrong (-1), wrong (+0) | wrong (+0), wrong (-2), idk (+1.5) |

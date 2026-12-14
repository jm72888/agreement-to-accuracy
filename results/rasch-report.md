# Many-facet Rasch results (RQ1 fair scores, RQ2 graders)

Built by scripts/rasch.py. Rating scale model: essay ability, grader harshness, skill difficulty, shared step points. Joint maximum likelihood (the FACETS method), human graders only, all 6,330 usable essays and 88,614 ratings. AI judges are added afterwards as anchored graders, so the humans set the yardstick.

## Checks before using the correction (plan section 6, RQ1)

- Model converged: yes.
- Grader network: 1 connected part (every grader is linked to every other through shared essays).
- Grader fit: 27 of 27 human graders have infit and outfit between 0.5 and 1.5.
- Step points (1-2, 2-3, 3-4, 4-5 boundaries, logits): -7.02, -1.83, +2.16, +6.70 (in order).
- Skill difficulty (logits, higher = harder to score well on): Overall -0.01, Cohesion -0.09, Syntax +0.30, Vocabulary -0.53, Phraseology -0.06, Grammar +0.30, Conventions +0.10.
- Essay ability reliability (separation): 0.94.

## RQ1 with Rasch fair scores

Yardstick: each test essay's fair score (the score an average grader would give), built from one grader's seven ratings with that grader's harshness taken out. A human is scored against the fair score built from the other grader; each AI is scored against the same two fair scores. Gap = AI minus human. The AI's own harshness is not removed.

### Overall score: Correlation

| Judge | AI with fair score | Human with fair score | Gap | 95% interval | Verdict |
|---|---|---|---|---|---|
| sonnet | 0.591 | 0.646 | -0.054 | -0.077 to -0.032 | less accurate |
| haiku | 0.509 | 0.646 | -0.137 | -0.163 to -0.112 | less accurate |
| opus | 0.659 | 0.646 | +0.014 | -0.005 to +0.033 | as good as |
| fable | 0.687 | 0.646 | +0.042 | +0.024 to +0.060 | more accurate |
| qwen | 0.580 | 0.646 | -0.066 | -0.090 to -0.042 | less accurate |

### All seven scores: Correlation gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.05 (less accurate) | +0.04 (more accurate) | +0.01 (as good as) | +0.01 (as good as) | -0.00 (as good as) | -0.03 (less accurate) | -0.07 (less accurate) |
| haiku | -0.14 (less accurate) | -0.05 (less accurate) | -0.07 (less accurate) | -0.15 (less accurate) | -0.38 (less accurate) | -0.21 (less accurate) | -0.19 (less accurate) |
| opus | +0.01 (as good as) | +0.08 (more accurate) | +0.07 (more accurate) | +0.08 (more accurate) | +0.07 (more accurate) | +0.07 (more accurate) | +0.00 (as good as) |
| fable | +0.04 (more accurate) | +0.08 (more accurate) | +0.09 (more accurate) | +0.07 (more accurate) | +0.09 (more accurate) | +0.07 (more accurate) | +0.05 (more accurate) |
| qwen | -0.07 (less accurate) | +0.03 (more accurate) | -0.02 (as good as) | +0.01 (as good as) | -0.03 (less accurate) | -0.02 (as good as) | -0.00 (as good as) |

### Overall score: QWK

| Judge | AI with fair score | Human with fair score | Gap | 95% interval | Verdict |
|---|---|---|---|---|---|
| sonnet | 0.215 | 0.547 | -0.331 | -0.351 to -0.310 | less accurate |
| haiku | 0.305 | 0.547 | -0.242 | -0.265 to -0.218 | less accurate |
| opus | 0.311 | 0.547 | -0.235 | -0.255 to -0.215 | less accurate |
| fable | 0.485 | 0.547 | -0.062 | -0.082 to -0.042 | less accurate |
| qwen | 0.334 | 0.547 | -0.213 | -0.235 to -0.190 | less accurate |

### All seven scores: QWK gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.33 (less accurate) | -0.19 (less accurate) | -0.26 (less accurate) | -0.31 (less accurate) | -0.29 (less accurate) | -0.30 (less accurate) | -0.28 (less accurate) |
| haiku | -0.24 (less accurate) | -0.16 (less accurate) | -0.17 (less accurate) | -0.32 (less accurate) | -0.46 (less accurate) | -0.40 (less accurate) | -0.38 (less accurate) |
| opus | -0.24 (less accurate) | -0.09 (less accurate) | -0.19 (less accurate) | -0.20 (less accurate) | -0.20 (less accurate) | -0.25 (less accurate) | -0.28 (less accurate) |
| fable | -0.06 (less accurate) | +0.08 (more accurate) | +0.01 (as good as) | +0.02 (as good as) | -0.00 (as good as) | -0.07 (less accurate) | -0.11 (less accurate) |
| qwen | -0.21 (less accurate) | -0.14 (less accurate) | -0.16 (less accurate) | -0.22 (less accurate) | -0.41 (less accurate) | -0.18 (less accurate) | -0.17 (less accurate) |

## RQ2: every grader on one scale

Harshness: positive = harsher than the average human grader. Points = how much lower this grader's scores run than an average grader's on the same essays (1-5 scale). Infit/outfit near 1 = ratings as consistent as the model expects; below 0.5 = too predictable (e.g. always the same score); above 1.5 = erratic. The AIs are measured on essays they didn't help estimate, a slightly stricter test than the humans get.

| Grader | Kind | Ratings | Test essays | Harshness (logits, ±SE) | Harshness (points) | Rank by harshness (1 = harshest) | Infit | Outfit |
|---|---|---|---|---|---|---|---|---|
| sonnet | AI | 17,626 | 2,518 | +3.91 ± 0.02 | +0.87 | 1 of 32 | 0.82 | 0.78 |
| opus | AI | 17,626 | 2,518 | +3.63 ± 0.02 | +0.81 | 2 of 32 | 0.98 | 0.97 |
| haiku | AI | 17,626 | 2,518 | +3.50 ± 0.02 | +0.79 | 3 of 32 | 1.46 | 1.53 |
| qwen | AI | 17,626 | 2,518 | +3.44 ± 0.02 | +0.77 | 4 of 32 | 1.72 | 1.85 |
| rater_9 | human | 4,157 | 223 | +1.82 ± 0.03 | +0.44 | 5 of 32 | 0.84 | 0.84 |
| fable | AI | 17,626 | 2,518 | +1.67 ± 0.02 | +0.39 | 6 of 32 | 1.00 | 1.00 |
| rater_11 | human | 7,602 | 417 | +1.40 ± 0.02 | +0.33 | 7 of 32 | 0.82 | 0.80 |
| rater_26 | human | 1,133 | 59 | +0.90 ± 0.06 | +0.22 | 8 of 32 | 0.88 | 0.88 |
| rater_8 | human | 2,065 | 117 | +0.78 ± 0.04 | +0.19 | 9 of 32 | 0.94 | 0.94 |
| rater_14 | human | 154 | 8 | +0.77 ± 0.17 | +0.18 | 10 of 32 | 0.77 | 0.73 |
| rater_21 | human | 1,974 | 102 | +0.76 ± 0.05 | +0.18 | 11 of 32 | 0.78 | 0.77 |
| rater_25 | human | 161 | 10 | +0.37 ± 0.16 | +0.09 | 12 of 32 | 0.90 | 0.91 |
| rater_7 | human | 5,319 | 292 | +0.37 ± 0.03 | +0.09 | 13 of 32 | 1.08 | 1.09 |
| rater_18 | human | 5,684 | 329 | +0.22 ± 0.03 | +0.05 | 14 of 32 | 0.75 | 0.74 |
| rater_10 | human | 3,836 | 214 | +0.21 ± 0.03 | +0.05 | 15 of 32 | 1.01 | 1.00 |
| rater_1 | human | 4,039 | 244 | +0.21 ± 0.03 | +0.05 | 16 of 32 | 0.89 | 0.88 |
| rater_22 | human | 1,330 | 70 | +0.20 ± 0.06 | +0.05 | 17 of 32 | 0.91 | 0.91 |
| rater_24 | human | 1,225 | 70 | +0.18 ± 0.06 | +0.04 | 18 of 32 | 0.92 | 0.92 |
| rater_27 | human | 2,282 | 131 | +0.02 ± 0.04 | +0.01 | 19 of 32 | 1.04 | 1.04 |
| rater_3 | human | 1,547 | 111 | +0.01 ± 0.05 | +0.00 | 20 of 32 | 0.91 | 0.91 |
| rater_6 | human | 5,781 | 367 | +0.00 ± 0.03 | +0.00 | 21 of 32 | 1.03 | 1.04 |
| rater_12 | human | 6,300 | 340 | -0.32 ± 0.03 | -0.08 | 22 of 32 | 0.89 | 0.88 |
| rater_2 | human | 7,426 | 412 | -0.32 ± 0.02 | -0.08 | 23 of 32 | 0.95 | 0.95 |
| rater_13 | human | 4,711 | 268 | -0.48 ± 0.03 | -0.12 | 24 of 32 | 0.82 | 0.81 |
| rater_20 | human | 420 | 22 | -0.50 ± 0.10 | -0.12 | 25 of 32 | 0.79 | 0.79 |
| rater_16 | human | 2,338 | 142 | -0.50 ± 0.04 | -0.12 | 26 of 32 | 0.85 | 0.85 |
| rater_4 | human | 2,961 | 171 | -0.70 ± 0.04 | -0.17 | 27 of 32 | 0.95 | 0.95 |
| rater_23 | human | 3,920 | 233 | -0.88 ± 0.03 | -0.21 | 28 of 32 | 0.83 | 0.83 |
| rater_5 | human | 910 | 48 | -0.94 ± 0.07 | -0.23 | 29 of 32 | 0.98 | 0.97 |
| rater_17 | human | 539 | 30 | -0.97 ± 0.09 | -0.23 | 30 of 32 | 0.95 | 0.96 |
| rater_15 | human | 5,410 | 291 | -1.11 ± 0.03 | -0.27 | 31 of 32 | 1.04 | 1.05 |
| rater_19 | human | 5,390 | 315 | -1.52 ± 0.03 | -0.36 | 32 of 32 | 1.00 | 1.01 |

Median human: harshness +0.02 logits (+0.01 points), infit 0.91, outfit 0.91. Human harshness ranges from -0.36 to +0.44 points.

## RQ2: harshness on each skill (logits)

Positive = harsher on that skill than the average grader is overall. Each grader's harshness is estimated separately for each skill, with essay ability and skill difficulty held fixed.

| Grader | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| median human | +0.03 | -0.18 | +0.05 | -0.13 | -0.16 | -0.09 | -0.17 |
| harshest human | +2.28 | +2.26 | +1.75 | +1.28 | +1.66 | +2.01 | +2.47 |
| sonnet | +4.01 | +3.39 | +3.68 | +4.45 | +4.06 | +4.00 | +3.77 |
| haiku | +2.34 | +2.29 | +2.06 | +3.46 | +4.65 | +5.00 | +4.93 |
| opus | +3.39 | +2.64 | +3.53 | +3.34 | +3.49 | +4.51 | +4.57 |
| fable | +1.80 | +0.86 | +1.62 | +0.99 | +1.64 | +2.20 | +2.70 |
| qwen | +2.39 | +2.65 | +2.63 | +3.10 | +7.74 | +3.10 | +2.88 |

## Caveat for the per-skill fair-score results: how much each judge's skills move together

The Rasch yardstick has one ability per essay, so its six skill fair scores all rank essays the same way. A judge whose skill scores move together (a halo) lines up with that yardstick more easily than one who scores each skill on its own merits. Read the per-skill fair-score results with this in mind; the classical per-skill results (rq1-report.md) don't have this issue.

| Judge | Mean correlation among the six skill scores |
|---|---|
| single grader (mean of grader 1 and 2) | 0.57 |
| sonnet | 0.71 |
| haiku | 0.45 |
| opus | 0.69 |
| fable | 0.72 |
| qwen | 0.90 |

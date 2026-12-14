# PERSUADE: the English-learner gap, in depth (exploratory)

Built by scripts/persuade_el_deep_dive.py. Added 2026-12-11 after the RQ6 gap was seen, so everything here is exploratory. Non-English-learner numbers are weighted back to the full test half. English learners: 103 essays; others: 372 (25 essays with unknown status left out).

## Who the English learners are

| | English learners | Others (weighted) |
|---|---|---|
| Final (human) score, mean | 3.03 | 3.54 |
| Words, mean | 403 | 422 |
| Misspelled words, % | 0.72 | 0.17 |
| Sentences starting lowercase, % | 11.3 | 4.4 |
| Economically disadvantaged, % | 72 | 36 |
| Identified disability, % | 19 | 9 |

Final scores, English learners: 1: 5, 2: 24, 3: 43, 4: 25, 5: 6 (none scored 6).

## 1. Raw error vs error at the same score

Raw = AI minus final score, averaged. 'Same score' = the RQ6 gap (controls for the final score).

| Judge | AI mean, EL | Final mean, EL | Raw error, EL | Raw error, others | Gap at same score |
|---|---|---|---|---|---|
| Sonnet | 2.58 | 3.03 | -0.45 | -0.45 | -0.26 (± 0.10) |
| Haiku | 2.74 | 3.03 | -0.29 | -0.46 | -0.19 (± 0.11) |
| Opus | 2.49 | 3.03 | -0.54 | -0.31 | -0.44 (± 0.11) |
| Fable | 2.70 | 3.03 | -0.33 | -0.17 | -0.32 (± 0.12) |
| Qwen | 3.07 | 3.03 | +0.04 | +0.10 | -0.39 (± 0.11) |

### Error at each final-score level (AI minus final score)

| Judge | Score 2 (EL 24) | Score 3 (EL 43) | Score 4 (EL 25) | Score 5 (EL 6) |
|---|---|---|---|---|
| Sonnet | +0.12 vs +0.37 | -0.42 vs -0.12 | -1.00 vs -0.73 | -1.83 vs -1.27 |
| Haiku | +0.71 vs +0.60 | -0.33 vs -0.09 | -1.04 vs -0.74 | -1.83 vs -1.50 |
| Opus | +0.12 vs +0.30 | -0.53 vs -0.06 | -1.04 vs -0.49 | -1.83 vs -0.90 |
| Fable | +0.25 vs +0.30 | -0.35 vs +0.09 | -0.76 vs -0.34 | -1.17 vs -0.67 |
| Qwen | +0.83 vs +1.00 | +0.12 vs +0.52 | -0.68 vs -0.12 | -1.50 vs -0.86 |

Each cell: English learners vs others. Score 5 has only 6 English-learner essays.

### How often the AI is a full point or more below the final score

| Judge | EL: 1+ below | Others: 1+ below | EL: 2+ below | Others: 2+ below |
|---|---|---|---|---|
| Sonnet | 47% | 45% | 6% | 10% |
| Haiku | 43% | 46% | 7% | 15% |
| Opus | 50% | 37% | 8% | 3% |
| Fable | 39% | 29% | 2% | 1% |
| Qwen | 23% | 26% | 3% | 5% |

## 2. Does the gap survive other explanations?

Gap at the same final score (points), adding controls one set at a time. ± = 95% interval.

| Judge | As in RQ6 | + disability, economic | + length | + topic | + all three | Unweighted |
|---|---|---|---|---|---|---|
| Sonnet | -0.26 (± 0.10) | -0.23 (± 0.10) | -0.30 (± 0.10) | -0.41 (± 0.13) | -0.39 (± 0.14) | -0.23 |
| Haiku | -0.19 (± 0.11) | -0.12 (± 0.12) | -0.19 (± 0.12) | -0.28 (± 0.13) | -0.20 (± 0.15) | -0.14 |
| Opus | -0.44 (± 0.11) | -0.40 (± 0.11) | -0.48 (± 0.12) | -0.50 (± 0.13) | -0.46 (± 0.14) | -0.42 |
| Fable | -0.32 (± 0.12) | -0.27 (± 0.12) | -0.37 (± 0.13) | -0.41 (± 0.15) | -0.38 (± 0.17) | -0.29 |
| Qwen | -0.39 (± 0.11) | -0.30 (± 0.12) | -0.38 (± 0.11) | -0.40 (± 0.15) | -0.31 (± 0.16) | -0.33 |

## 3. Do surface errors explain it?

| Judge | Gap, as in RQ6 | + misspellings | + misspellings, lowercase starts |
|---|---|---|---|
| Sonnet | -0.26 (± 0.10) | -0.22 (± 0.10) | -0.20 (± 0.10) |
| Haiku | -0.19 (± 0.11) | -0.15 (± 0.11) | -0.14 (± 0.11) |
| Opus | -0.44 (± 0.11) | -0.42 (± 0.11) | -0.40 (± 0.11) |
| Fable | -0.32 (± 0.12) | -0.28 (± 0.12) | -0.26 (± 0.12) |
| Qwen | -0.39 (± 0.11) | -0.34 (± 0.12) | -0.32 (± 0.12) |

These are rough measures: they catch spelling and capitals, not grammar, word choice or phrasing.

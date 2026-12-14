# RQ1 results: AI vs a second trained grader (ELLIPSE test essays)

Built by scripts/analysis_rq1.py, following analysis-plan.md section 6c. Gap = the AI's mean agreement with the two graders minus the graders' agreement with each other. 95% bootstrap interval (2000 draws, by essay). Verdict margin ±0.05.

## Inclusion (a run needs 95%+ usable scores)

| Judge | Scored | Usable | Share | Included |
|---|---|---|---|---|
| sonnet | 2518 | 2518 | 100.0% | yes |
| haiku | 2518 | 2518 | 100.0% | yes |
| opus | 2518 | 2518 | 100.0% | yes |
| fable | 2518 | 2518 | 100.0% | yes |
| qwen | 2518 | 2518 | 100.0% | yes |

## Overall score: Correlation

| Judge | AI with grader 1 | AI with grader 2 | Grader 1 with grader 2 | Gap | 95% interval | Verdict |
|---|---|---|---|---|---|---|
| sonnet | 0.541 | 0.530 | 0.581 | -0.045 | -0.071 to -0.021 | less accurate |
| haiku | 0.461 | 0.448 | 0.581 | -0.127 | -0.154 to -0.099 | less accurate |
| opus | 0.594 | 0.573 | 0.581 | +0.003 | -0.021 to +0.026 | as good as |
| fable | 0.616 | 0.588 | 0.581 | +0.021 | -0.001 to +0.043 | as good as |
| qwen | 0.510 | 0.502 | 0.581 | -0.075 | -0.103 to -0.049 | less accurate |
| baseline: length only | 0.181 | 0.183 | 0.581 | -0.399 | -0.438 to -0.360 | less accurate |
| baseline: always most common | 0.000 | 0.000 | 0.581 | -0.581 | -0.605 to -0.556 | less accurate |

## Overall score: QWK

| Judge | AI with grader 1 | AI with grader 2 | Grader 1 with grader 2 | Gap | 95% interval | Verdict |
|---|---|---|---|---|---|---|
| sonnet | 0.228 | 0.227 | 0.580 | -0.352 | -0.374 to -0.329 | less accurate |
| haiku | 0.312 | 0.310 | 0.580 | -0.268 | -0.294 to -0.242 | less accurate |
| opus | 0.332 | 0.325 | 0.580 | -0.251 | -0.274 to -0.228 | less accurate |
| fable | 0.503 | 0.488 | 0.580 | -0.084 | -0.107 to -0.062 | less accurate |
| qwen | 0.341 | 0.344 | 0.580 | -0.238 | -0.263 to -0.213 | less accurate |
| baseline: length only | 0.003 | 0.009 | 0.580 | -0.574 | -0.603 to -0.544 | less accurate |
| baseline: always most common | 0.000 | 0.000 | 0.580 | -0.580 | -0.604 to -0.554 | less accurate |

## All seven scores: QWK gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.35 (less accurate) | -0.24 (less accurate) | -0.28 (less accurate) | -0.29 (less accurate) | -0.30 (less accurate) | -0.32 (less accurate) | -0.28 (less accurate) |
| haiku | -0.27 (less accurate) | -0.24 (less accurate) | -0.22 (less accurate) | -0.29 (less accurate) | -0.45 (less accurate) | -0.43 (less accurate) | -0.38 (less accurate) |
| opus | -0.25 (less accurate) | -0.16 (less accurate) | -0.20 (less accurate) | -0.19 (less accurate) | -0.21 (less accurate) | -0.27 (less accurate) | -0.28 (less accurate) |
| fable | -0.08 (less accurate) | -0.04 (less accurate) | -0.04 (less accurate) | -0.03 (inconclusive) | -0.03 (less accurate) | -0.07 (less accurate) | -0.12 (less accurate) |
| qwen | -0.24 (less accurate) | -0.22 (less accurate) | -0.19 (less accurate) | -0.22 (less accurate) | -0.40 (less accurate) | -0.21 (less accurate) | -0.23 (less accurate) |
| baseline: length only | -0.57 (less accurate) | -0.51 (less accurate) | -0.51 (less accurate) | -0.44 (less accurate) | -0.48 (less accurate) | -0.52 (less accurate) | -0.52 (less accurate) |
| baseline: always most common | -0.58 (less accurate) | -0.51 (less accurate) | -0.50 (less accurate) | -0.47 (less accurate) | -0.50 (less accurate) | -0.52 (less accurate) | -0.51 (less accurate) |

## All seven scores: correlation gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.05 (less accurate) | -0.02 (inconclusive) | -0.03 (less accurate) | +0.01 (as good as) | -0.04 (less accurate) | -0.05 (less accurate) | -0.05 (less accurate) |
| haiku | -0.13 (less accurate) | -0.13 (less accurate) | -0.12 (less accurate) | -0.12 (less accurate) | -0.31 (less accurate) | -0.21 (less accurate) | -0.14 (less accurate) |
| opus | +0.00 (as good as) | +0.00 (as good as) | +0.03 (more accurate) | +0.05 (more accurate) | +0.03 (more accurate) | +0.03 (more accurate) | +0.01 (as good as) |
| fable | +0.02 (as good as) | +0.00 (as good as) | +0.04 (more accurate) | +0.02 (inconclusive) | +0.05 (more accurate) | +0.05 (more accurate) | +0.05 (more accurate) |
| qwen | -0.07 (less accurate) | -0.07 (less accurate) | -0.06 (less accurate) | -0.03 (inconclusive) | -0.05 (less accurate) | -0.08 (less accurate) | -0.08 (less accurate) |
| baseline: length only | -0.40 (less accurate) | -0.32 (less accurate) | -0.38 (less accurate) | -0.25 (less accurate) | -0.31 (less accurate) | -0.47 (less accurate) | -0.39 (less accurate) |
| baseline: always most common | -0.58 (less accurate) | -0.51 (less accurate) | -0.50 (less accurate) | -0.47 (less accurate) | -0.50 (less accurate) | -0.53 (less accurate) | -0.51 (less accurate) |

## Industry check (QWK no more than 0.10 below human-human), Overall and all seven

| Judge | Overall QWK gap | Passes on Overall | Scores passing (of 7) |
|---|---|---|---|
| sonnet | -0.352 | no | 0 |
| haiku | -0.268 | no | 0 |
| opus | -0.251 | no | 0 |
| fable | -0.084 | yes | 6 |
| qwen | -0.238 | no | 0 |
| baseline: length only | -0.574 | no | 0 |
| baseline: always most common | -0.580 | no | 0 |

## True-score correlation, Overall (AI vs a single grader)

| Judge | AI with true score | Single grader with true score | AI with the graders' average |
|---|---|---|---|
| sonnet | 0.703 | 0.762 | 0.602 |
| haiku | 0.596 | 0.762 | 0.511 |
| opus | 0.766 | 0.762 | 0.657 |
| fable | 0.790 | 0.762 | 0.678 |
| qwen | 0.664 | 0.762 | 0.569 |
| baseline: length only | 0.239 | 0.762 | 0.205 |
| baseline: always most common | 0.000 | 0.762 | 0.000 |

## Uto's ceilings, Overall (Uto, 2026)

With graders this noisy, no judge can agree with a single grader perfectly. Best possible agreement with one grader = sqrt(grader-grader agreement); a judge exactly as good as a human reaches the grader-grader agreement itself. Share of ceiling = AI's agreement / best possible.

| Judge | Measure | AI with one grader | Human level | Best possible | AI's share of best possible |
|---|---|---|---|---|---|
| sonnet | r | 0.536 | 0.581 | 0.762 | 70% |
| sonnet | QWK | 0.227 | 0.580 | 0.761 | 30% |
| haiku | r | 0.454 | 0.581 | 0.762 | 60% |
| haiku | QWK | 0.311 | 0.580 | 0.761 | 41% |
| opus | r | 0.584 | 0.581 | 0.762 | 77% |
| opus | QWK | 0.329 | 0.580 | 0.761 | 43% |
| fable | r | 0.602 | 0.581 | 0.762 | 79% |
| fable | QWK | 0.495 | 0.580 | 0.761 | 65% |
| qwen | r | 0.506 | 0.581 | 0.762 | 66% |
| qwen | QWK | 0.342 | 0.580 | 0.761 | 45% |
| baseline: length only | r | 0.182 | 0.581 | 0.762 | 24% |
| baseline: length only | QWK | 0.006 | 0.580 | 0.761 | 1% |
| baseline: always most common | r | 0.000 | 0.581 | 0.762 | 0% |
| baseline: always most common | QWK | 0.000 | 0.580 | 0.761 | 0% |

## Scale use, Overall

| Judge | Mean (graders' mean) | SD (single grader SD) | Share 1 / 2 / 3 / 4 / 5 |
|---|---|---|---|
| sonnet | 2.20 (3.10) | 0.46 (0.70) | 2% / 75% / 22% / 0% / 0% |
| haiku | 2.55 (3.10) | 0.52 (0.70) | 0% / 45% / 53% / 1% / 0% |
| opus | 2.33 (3.10) | 0.57 (0.70) | 4% / 60% / 35% / 1% / 0% |
| fable | 2.67 (3.10) | 0.64 (0.70) | 1% / 39% / 52% / 8% / 0% |
| qwen | 2.54 (3.10) | 0.52 (0.70) | 1% / 46% / 53% / 1% / 0% |
| baseline: length only | 3.02 (3.10) | 0.15 (0.70) | 0% / 0% / 98% / 2% / 0% |
| baseline: always most common | 3.00 (3.10) | 0.00 (0.70) | 0% / 0% / 100% / 0% / 0% |
| single grader | | | 0% / 18% / 55% / 25% / 2% |

## Robustness: without the 293 test essays with a 2-point grader gap on any score (Overall)

| Judge | Essays | r gap (interval) verdict | QWK gap (interval) verdict |
|---|---|---|---|
| sonnet | 2225 | -0.067 (-0.095 to -0.042) less accurate | -0.375 (-0.399 to -0.351) less accurate |
| haiku | 2225 | -0.144 (-0.172 to -0.117) less accurate | -0.288 (-0.313 to -0.263) less accurate |
| opus | 2225 | -0.017 (-0.043 to +0.007) as good as | -0.271 (-0.296 to -0.249) less accurate |
| fable | 2225 | +0.006 (-0.016 to +0.028) as good as | -0.100 (-0.124 to -0.076) less accurate |
| qwen | 2225 | -0.089 (-0.115 to -0.063) less accurate | -0.254 (-0.280 to -0.229) less accurate |
| baseline: length only | 2225 | -0.418 (-0.461 to -0.377) less accurate | -0.602 (-0.633 to -0.572) less accurate |
| baseline: always most common | 2225 | -0.609 (-0.633 to -0.585) less accurate | -0.608 (-0.632 to -0.583) less accurate |

## Calibrated condition (labelled: the AI's harshness is corrected here)

Each judge's scores are mapped onto the graders' scale with a straight line fitted on the 100 calibration essays (train set), then applied to the test essays. A straight line can't change a correlation, so the r results above stand; only QWK (exact level) can move.

### Overall score: QWK before and after calibration

| Judge | QWK gap before | QWK gap calibrated (interval) | Verdict calibrated | Industry check calibrated |
|---|---|---|---|---|
| sonnet | -0.352 | -0.096 (-0.123 to -0.069) | less accurate | pass |
| haiku | -0.268 | -0.529 (-0.557 to -0.499) | less accurate | fail |
| opus | -0.251 | -0.050 (-0.073 to -0.025) | less accurate | pass |
| fable | -0.084 | -0.296 (-0.329 to -0.264) | less accurate | fail |
| qwen | -0.238 | -0.526 (-0.554 to -0.497) | less accurate | fail |

### All seven scores: calibrated QWK gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions | Industry check (of 7) |
|---|---|---|---|---|---|---|---|---|
| sonnet | -0.10 (less accurate) | -0.08 (less accurate) | -0.09 (less accurate) | -0.03 (inconclusive) | -0.09 (less accurate) | -0.13 (less accurate) | -0.10 (less accurate) | 5 |
| haiku | -0.53 (less accurate) | -0.23 (less accurate) | -0.46 (less accurate) | -0.16 (less accurate) | -0.50 (less accurate) | -0.28 (less accurate) | -0.18 (less accurate) | 0 |
| opus | -0.05 (less accurate) | -0.09 (less accurate) | -0.28 (less accurate) | -0.00 (as good as) | -0.35 (less accurate) | +0.00 (as good as) | -0.01 (as good as) | 5 |
| fable | -0.30 (less accurate) | -0.04 (less accurate) | -0.24 (less accurate) | -0.16 (less accurate) | -0.23 (less accurate) | -0.27 (less accurate) | -0.26 (less accurate) | 1 |
| qwen | -0.53 (less accurate) | -0.16 (less accurate) | -0.35 (less accurate) | -0.42 (less accurate) | -0.47 (less accurate) | -0.28 (less accurate) | -0.39 (less accurate) | 0 |

### Scale use after calibration, Overall

| Judge | Mean (graders' mean) | SD (single grader SD) | Share 1 / 2 / 3 / 4 / 5 |
|---|---|---|---|
| sonnet | 3.20 (3.10) | 0.46 (0.70) | 0% / 2% / 75% / 22% / 0% |
| haiku | 3.01 (3.10) | 0.11 (0.70) | 0% / 0% / 99% / 1% / 0% |
| opus | 3.32 (3.10) | 0.55 (0.70) | 0% / 4% / 60% / 36% / 0% |
| fable | 3.07 (3.10) | 0.29 (0.70) | 0% / 1% / 91% / 8% / 0% |
| qwen | 3.00 (3.10) | 0.11 (0.70) | 0% / 1% / 99% / 1% / 0% |

### Exploratory: calibration that keeps the spread ("matched")

Not registered (added 2026-12-10). The least-squares line pulls predictions toward the middle, so most calibrated scores land on 3. This version maps each judge's scores so their mean and spread on the 100 calibration essays match a single grader's (linear equating).

| Judge | QWK gap: as scored | registered fit | matched (interval) | Verdict matched | Industry check matched (Overall; of 7) | Share 1 / 2 / 3 / 4 / 5 matched |
|---|---|---|---|---|---|---|
| sonnet | -0.352 | -0.096 | -0.075 (-0.103 to -0.047) | less accurate | pass; 7 | 2% / 0% / 75% / 22% / 0% |
| haiku | -0.268 | -0.529 | -0.159 (-0.186 to -0.133) | less accurate | fail; 0 | 0% / 45% / 0% / 53% / 1% |
| opus | -0.251 | -0.050 | -0.043 (-0.066 to -0.018) | less accurate | pass; 7 | 0% / 4% / 60% / 35% / 1% |
| fable | -0.084 | -0.296 | -0.065 (-0.088 to -0.043) | less accurate | pass; 7 | 1% / 39% / 52% / 0% / 8% |
| qwen | -0.238 | -0.526 | -0.112 (-0.138 to -0.087) | less accurate | fail; 4 | 1% / 46% / 0% / 53% / 1% |

#### Matched: all seven scores, QWK gap (verdict)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.08 (less accurate) | -0.06 (less accurate) | -0.07 (less accurate) | -0.03 (inconclusive) | -0.07 (less accurate) | -0.08 (less accurate) | -0.07 (less accurate) |
| haiku | -0.16 (less accurate) | -0.15 (less accurate) | -0.14 (less accurate) | -0.15 (less accurate) | -0.32 (less accurate) | -0.22 (less accurate) | -0.15 (less accurate) |
| opus | -0.04 (less accurate) | -0.07 (less accurate) | -0.00 (as good as) | +0.00 (as good as) | -0.01 (as good as) | +0.00 (as good as) | -0.01 (as good as) |
| fable | -0.06 (less accurate) | -0.04 (less accurate) | -0.04 (less accurate) | -0.01 (as good as) | -0.03 (less accurate) | +0.01 (as good as) | -0.01 (as good as) |
| qwen | -0.11 (less accurate) | -0.09 (less accurate) | -0.09 (less accurate) | -0.08 (less accurate) | -0.07 (less accurate) | -0.13 (less accurate) | -0.13 (less accurate) |

### The fitted lines, Overall (graders' average = intercept + slope × AI score)

| Judge | Essays | Intercept | Slope | AI 2 becomes | AI 3 becomes | AI 4 becomes |
|---|---|---|---|---|---|---|
| sonnet | 100 | 1.14 | 0.90 | 2.94 | 3.85 | 4.75 |
| haiku | 100 | 1.46 | 0.65 | 2.77 | 3.43 | 4.08 |
| opus | 100 | 1.27 | 0.77 | 2.82 | 3.59 | 4.36 |
| fable | 100 | 0.97 | 0.78 | 2.53 | 3.30 | 4.08 |
| qwen | 100 | 1.26 | 0.72 | 2.69 | 3.40 | 4.12 |

# RQ4 results: consistency

Built by scripts/analysis_rq4.py. Repeat-run essays from the test set: Sonnet 300 essays x 3 runs; the other judges 100 of them x 3 runs. Change = mean absolute difference between two runs of the same judge (all three pairs averaged), against the difference between the two human graders on the same essays.

## Overall score

| Judge | Essays | Two runs differ | Two graders differ | Mean change, re-run | Mean change, switch grader | Difference (95% interval) | H4 (re-run changes less) | All 3 runs identical |
|---|---|---|---|---|---|---|---|---|
| sonnet | 300 | 2% | 40% | 0.02 | 0.40 | -0.37 (-0.43 to -0.32) | supported | 97% |
| haiku | 100 | 7% | 31% | 0.07 | 0.31 | -0.24 (-0.34 to -0.15) | supported | 90% |
| opus | 100 | 2% | 31% | 0.02 | 0.31 | -0.29 (-0.38 to -0.20) | supported | 97% |
| fable | 100 | 9% | 31% | 0.09 | 0.31 | -0.22 (-0.32 to -0.12) | supported | 86% |
| qwen | 100 | 1% | 31% | 0.01 | 0.31 | -0.30 (-0.39 to -0.21) | supported | 98% |

## All seven scores: mean change on re-run (switching graders in brackets)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions | H4 supported (of 7) |
|---|---|---|---|---|---|---|---|---|
| sonnet | 0.02 (0.40) | 0.05 (0.53) | 0.02 (0.45) | 0.02 (0.50) | 0.02 (0.47) | 0.03 (0.49) | 0.03 (0.45) | 7 |
| haiku | 0.07 (0.31) | 0.07 (0.55) | 0.07 (0.44) | 0.09 (0.50) | 0.09 (0.46) | 0.08 (0.44) | 0.09 (0.49) | 7 |
| opus | 0.02 (0.31) | 0.02 (0.55) | 0.02 (0.44) | 0.05 (0.50) | 0.02 (0.46) | 0.05 (0.44) | 0.03 (0.49) | 7 |
| fable | 0.09 (0.31) | 0.13 (0.55) | 0.12 (0.44) | 0.07 (0.50) | 0.10 (0.46) | 0.11 (0.44) | 0.07 (0.49) | 7 |
| qwen | 0.01 (0.31) | 0.02 (0.55) | 0.03 (0.44) | 0.02 (0.50) | 0.02 (0.46) | 0.05 (0.44) | 0.03 (0.49) | 7 |

## Generalizability: share of score variance from real essay differences, one run (one grader for humans)

G near 1 = scores mostly reflect the essay; the rest is noise. For the AI, this is the same judge run again (re-test consistency); for humans it is a different grader (so it also includes grader differences). Variance from runs (a whole run scoring higher or lower) is shown for the AI.

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet: G (run variance) | 0.96 (0.000) | 0.92 (0.000) | 0.96 (0.000) | 0.96 (0.000) | 0.95 (0.000) | 0.94 (0.000) | 0.95 (0.000) |
| haiku: G (run variance) | 0.87 (0.000) | 0.86 (0.000) | 0.86 (0.000) | 0.81 (0.000) | 0.39 (0.000) | 0.75 (0.000) | 0.80 (0.000) |
| opus: G (run variance) | 0.97 (0.000) | 0.97 (0.000) | 0.98 (0.000) | 0.93 (0.000) | 0.97 (0.000) | 0.95 (0.000) | 0.96 (0.000) |
| fable: G (run variance) | 0.91 (0.000) | 0.87 (0.000) | 0.89 (0.001) | 0.91 (0.000) | 0.91 (0.001) | 0.90 (0.000) | 0.93 (0.000) |
| qwen: G (run variance) | 0.98 (0.000) | 0.97 (0.000) | 0.97 (0.000) | 0.97 (0.000) | 0.96 (0.000) | 0.96 (0.000) | 0.96 (0.001) |
| humans, Sonnet's 300 essays: one grader | 0.74 | 0.62 | 0.68 | 0.58 | 0.67 | 0.65 | 0.67 |

## Sonnet: same prompt re-run vs a second wording of the prompt (300 essays)

| Score | QWK run 1 vs run 2 | QWK run 1 vs second wording | Changed on re-run | Changed with new wording | Mean shift from new wording |
|---|---|---|---|---|---|
| Overall | 0.957 | 0.927 | 2% | 4% | +0.00 |
| Cohesion | 0.928 | 0.904 | 5% | 6% | -0.02 |
| Syntax | 0.963 | 0.933 | 2% | 4% | -0.00 |
| Vocabulary | 0.955 | 0.910 | 2% | 5% | -0.01 |
| Phraseology | 0.950 | 0.926 | 3% | 4% | +0.00 |
| Grammar | 0.924 | 0.908 | 4% | 5% | +0.00 |
| Conventions | 0.949 | 0.919 | 3% | 5% | +0.00 |

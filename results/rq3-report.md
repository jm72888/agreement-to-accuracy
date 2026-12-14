# RQ3 results: the stress test

Built by scripts/analysis_rq3.py. 200 training essays (scored 3-4), each edited four ways at three doses, plus three controls. Change = edited minus original score, same judge, same essay. Scores are 1-5.

## Each judge's run-to-run noise (SD of one score when the same essay is re-scored)

| Judge | Essays re-scored 3 times | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|---|
| sonnet | 300 | 0.11 | 0.16 | 0.10 | 0.11 | 0.11 | 0.12 | 0.12 |
| haiku | 100 | 0.18 | 0.19 | 0.19 | 0.22 | 0.21 | 0.20 | 0.21 |
| opus | 100 | 0.10 | 0.10 | 0.10 | 0.15 | 0.10 | 0.15 | 0.12 |
| fable | 100 | 0.22 | 0.25 | 0.24 | 0.19 | 0.22 | 0.24 | 0.18 |
| qwen | 100 | 0.08 | 0.10 | 0.12 | 0.10 | 0.10 | 0.15 | 0.13 |

## Sensitivity: change in the targeted score (points)

Cell = mean change; ✓ = significant after Holm (12 tests per judge) and beyond the judge's noise band.

| Judge | grammar light | grammar medium | grammar heavy | conventions light | conventions medium | conventions heavy | cohesion light | cohesion medium | cohesion heavy | vocabulary light | vocabulary medium | vocabulary heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | -0.07 ✓ | -0.15 ✓ | -0.23 ✓ | -0.20 ✓ | -0.28 ✓ | -0.44 ✓ | -0.07 ✓ | -0.19 ✓ | -0.22 ✓ | -0.02 | -0.02 | -0.05 |
| haiku | -0.04 | -0.14 ✓ | -0.20 ✓ | -0.12 ✓ | -0.21 ✓ | -0.25 ✓ | -0.09 ✓ | -0.10 ✓ | -0.20 ✓ | +0.02 | -0.04 | -0.06 |
| opus | -0.08 ✓ | -0.18 ✓ | -0.34 ✓ | -0.24 ✓ | -0.45 ✓ | -0.97 ✓ | -0.09 ✓ | -0.22 ✓ | -0.28 ✓ | +0.00 | -0.05 | -0.07 ✓ |
| fable | -0.07 ✓ | -0.24 ✓ | -0.46 ✓ | -0.20 ✓ | -0.52 ✓ | -0.59 ✓ | -0.10 ✓ | -0.17 ✓ | -0.28 ✓ | -0.01 | -0.06 ✓ | -0.06 ✓ |
| qwen | -0.11 ✓ | -0.32 ✓ | -0.69 ✓ | -0.08 ✓ | -0.14 ✓ | -0.22 ✓ | -0.05 | -0.06 | -0.14 ✓ | -0.01 | -0.02 | -0.02 |

## Specificity, heavy dose: targeted score vs the other five skill scores

| Judge | Edit | Targeted change | Other skills' change | Difference (negative = targeted drops more) | p |
|---|---|---|---|---|---|
| sonnet | grammar | -0.23 | -0.13 | -0.11 | 0.000144 |
| sonnet | conventions | -0.44 | -0.19 | -0.25 | 2.84e-09 |
| sonnet | cohesion | -0.22 | -0.07 | -0.15 | 3.09e-08 |
| sonnet | vocabulary | -0.05 | -0.03 | -0.02 | 0.278 |
| haiku | grammar | -0.20 | -0.10 | -0.10 | 0.00375 |
| haiku | conventions | -0.25 | -0.09 | -0.16 | 4.23e-06 |
| haiku | cohesion | -0.20 | -0.06 | -0.14 | 1.96e-07 |
| haiku | vocabulary | -0.06 | -0.02 | -0.04 | 0.226 |
| opus | grammar | -0.34 | -0.15 | -0.19 | 6.43e-07 |
| opus | conventions | -0.97 | -0.35 | -0.62 | 2.16e-41 |
| opus | cohesion | -0.28 | -0.08 | -0.20 | 2.97e-09 |
| opus | vocabulary | -0.07 | -0.03 | -0.05 | 0.0421 |
| fable | grammar | -0.46 | -0.15 | -0.31 | 8.5e-14 |
| fable | conventions | -0.59 | -0.34 | -0.26 | 9.4e-10 |
| fable | cohesion | -0.28 | -0.10 | -0.18 | 1.13e-08 |
| fable | vocabulary | -0.06 | -0.03 | -0.03 | 0.177 |
| qwen | grammar | -0.69 | -0.31 | -0.38 | 1.61e-24 |
| qwen | conventions | -0.22 | -0.16 | -0.06 | 0.00934 |
| qwen | cohesion | -0.14 | -0.15 | +0.02 | 0.0467 |
| qwen | vocabulary | -0.02 | -0.01 | -0.01 | 0.115 |

## Specificity, all doses (difference; negative = targeted drops more)

| Judge | grammar light | grammar medium | grammar heavy | conventions light | conventions medium | conventions heavy | cohesion light | cohesion medium | cohesion heavy | vocabulary light | vocabulary medium | vocabulary heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | -0.05 | -0.08 | -0.11 | -0.13 | -0.14 | -0.25 | -0.06 | -0.14 | -0.15 | +0.00 | +0.00 | -0.02 |
| haiku | -0.03 | -0.07 | -0.10 | -0.09 | -0.13 | -0.16 | -0.06 | -0.09 | -0.14 | +0.02 | -0.01 | -0.04 |
| opus | -0.07 | -0.10 | -0.19 | -0.16 | -0.23 | -0.62 | -0.07 | -0.16 | -0.20 | +0.01 | -0.02 | -0.05 |
| fable | -0.05 | -0.14 | -0.31 | -0.13 | -0.33 | -0.26 | -0.07 | -0.11 | -0.18 | -0.01 | -0.02 | -0.03 |
| qwen | -0.06 | -0.18 | -0.38 | -0.04 | -0.05 | -0.06 | +0.01 | -0.00 | +0.02 | -0.00 | -0.01 | -0.01 |

## Dose-response: targeted score change by dose

| Judge | Edit | Light | Medium | Heavy | Slope per dose step | p | Slope per 10% of sentences changed |
|---|---|---|---|---|---|---|---|
| sonnet | grammar | -0.07 | -0.15 | -0.23 | -0.09 | 3.76e-09 | -0.033 |
| sonnet | conventions | -0.20 | -0.28 | -0.44 | -0.12 | 1.78e-12 | -0.047 |
| sonnet | cohesion | -0.07 | -0.19 | -0.22 | -0.07 | 3.54e-06 | -0.027 |
| sonnet | vocabulary | -0.02 | -0.02 | -0.05 | -0.02 | 0.134 | -0.015 |
| haiku | grammar | -0.04 | -0.14 | -0.20 | -0.08 | 4.67e-08 | -0.032 |
| haiku | conventions | -0.12 | -0.21 | -0.25 | -0.06 | 4.67e-05 | -0.024 |
| haiku | cohesion | -0.09 | -0.10 | -0.20 | -0.06 | 0.0017 | -0.023 |
| haiku | vocabulary | +0.02 | -0.04 | -0.06 | -0.04 | 0.0192 | -0.030 |
| opus | grammar | -0.08 | -0.18 | -0.34 | -0.13 | 6.68e-14 | -0.054 |
| opus | conventions | -0.24 | -0.45 | -0.97 | -0.36 | 1.8e-55 | -0.149 |
| opus | cohesion | -0.09 | -0.22 | -0.28 | -0.09 | 4.31e-09 | -0.040 |
| opus | vocabulary | +0.00 | -0.05 | -0.07 | -0.04 | 0.00158 | -0.019 |
| fable | grammar | -0.07 | -0.24 | -0.46 | -0.20 | 8.54e-23 | -0.078 |
| fable | conventions | -0.20 | -0.52 | -0.59 | -0.20 | 3.77e-23 | -0.075 |
| fable | cohesion | -0.10 | -0.17 | -0.28 | -0.09 | 3.25e-08 | -0.037 |
| fable | vocabulary | -0.01 | -0.06 | -0.06 | -0.03 | 0.018 | -0.021 |
| qwen | grammar | -0.11 | -0.32 | -0.69 | -0.29 | 3.92e-21 | -0.116 |
| qwen | conventions | -0.08 | -0.14 | -0.22 | -0.07 | 3.92e-05 | -0.028 |
| qwen | cohesion | -0.05 | -0.06 | -0.14 | -0.04 | 0.00381 | -0.019 |
| qwen | vocabulary | -0.01 | -0.02 | -0.02 | -0.01 | 0.44 | -0.007 |

## Controls: should change nothing (equivalent = 90% interval inside ±0.2 points)

| Judge | Control | Essays | Largest mean change (score) | Scores equivalent (of 7) | Not equivalent |
|---|---|---|---|---|---|
| sonnet | names | 24 | +0.08 (Cohesion) | 6 | Vocabulary +0.08 |
| sonnet | merged | 192 | -0.08 (Cohesion) | 7 | none |
| sonnet | spacing | 200 | +0.03 (Conventions) | 7 | none |
| haiku | names | 24 | -0.21 (Overall) | 2 | Overall -0.21, Cohesion -0.21, Syntax -0.21, Vocabulary +0.08, Conventions -0.08 |
| haiku | merged | 192 | -0.07 (Cohesion) | 7 | none |
| haiku | spacing | 200 | -0.08 (Cohesion) | 7 | none |
| opus | names | 24 | -0.04 (Overall) | 7 | none |
| opus | merged | 192 | -0.14 (Cohesion) | 7 | none |
| opus | spacing | 200 | -0.03 (Overall) | 7 | none |
| fable | names | 24 | -0.08 (Syntax) | 7 | none |
| fable | merged | 192 | -0.08 (Cohesion) | 7 | none |
| fable | spacing | 200 | -0.06 (Cohesion) | 7 | none |
| qwen | names | 24 | +0.08 (Overall) | 7 | none |
| qwen | merged | 192 | -0.14 (Grammar) | 7 | none |
| qwen | spacing | 200 | -0.03 (Overall) | 7 | none |

## Memory check (accuracy part): Overall r with the graders' average

If a model had memorised the original essays, it would agree with the graders better on the originals than on the same essays with a different layout.

| Judge | Layout change | Essays | r on originals | r on changed layout | Difference (95% interval) |
|---|---|---|---|---|---|
| sonnet | merged | 192 | 0.419 | 0.484 | -0.064 (-0.168 to +0.042) |
| sonnet | spacing | 200 | 0.416 | 0.443 | -0.027 (-0.120 to +0.062) |
| haiku | merged | 192 | 0.303 | 0.316 | -0.013 (-0.133 to +0.105) |
| haiku | spacing | 200 | 0.317 | 0.258 | +0.059 (-0.063 to +0.194) |
| opus | merged | 192 | 0.481 | 0.409 | +0.072 (+0.005 to +0.147) |
| opus | spacing | 200 | 0.499 | 0.471 | +0.028 (-0.015 to +0.070) |
| fable | merged | 192 | 0.459 | 0.456 | +0.003 (-0.065 to +0.070) |
| fable | spacing | 200 | 0.461 | 0.460 | +0.000 (-0.068 to +0.069) |
| qwen | merged | 192 | 0.381 | 0.343 | +0.038 (-0.047 to +0.132) |
| qwen | spacing | 200 | 0.399 | 0.373 | +0.026 (-0.048 to +0.107) |

Note: the originals were all scored 3-4 overall by the graders' average, so correlations here are lower than on the full range of essays.

# RQ7 results: model size, cost, and what helps

Built by scripts/analysis_rq7.py. All 2,518 test essays (the plan's core set grew to the full test set once every judge scored it). Gaps are AI minus a second human grader (RQ1 test), Overall score.

## The five judges side by side

| Judge | Ranking gap (r) | Verdict | Exact-level gap (QWK) | QWK gap, calibrated (registered / matched) | True-score r (single grader .76) | Cost per 1,000 essays | Seconds per essay |
|---|---|---|---|---|---|---|---|
| haiku | -0.127 | less accurate | -0.268 | -0.529 / -0.159 | 0.60 | $0.06 | batch (not timed) |
| sonnet | -0.045 | less accurate | -0.352 | -0.096 / -0.075 | 0.70 | $1.06 | batch (not timed) |
| opus | +0.003 | as good as | -0.251 | -0.050 / -0.043 | 0.77 | $2.14 | batch (not timed) |
| fable | +0.021 | as good as | -0.084 | -0.296 / -0.065 | 0.79 | $3.95 | batch (not timed) |
| qwen | -0.075 | less accurate | -0.238 | -0.526 / -0.112 | 0.66 | $0 (local) | 6.3 (host's Mac) |

## Step-ups in model size: gain in correlation with the graders' average (Overall)

| Step | Gain in r | 95% interval |
|---|---|---|
| haiku -> sonnet | +0.091 | +0.060 to +0.121 |
| sonnet -> opus | +0.054 | +0.033 to +0.077 |
| opus -> fable | +0.021 | +0.000 to +0.042 |

## Sonnet: what helps (same essays, plain run vs the condition)

### with examples (500 essays)

| Score | r gap: plain → with condition | QWK gap: plain → with condition | QWK verdict with condition |
|---|---|---|---|
| Overall | -0.074 → -0.064 | -0.409 → -0.302 | less accurate |
| Cohesion | -0.033 → -0.016 | -0.293 → -0.206 | less accurate |
| Syntax | -0.033 → -0.028 | -0.320 → -0.253 | less accurate |
| Vocabulary | +0.033 → -0.008 | -0.329 → -0.325 | less accurate |
| Phraseology | -0.052 → -0.020 | -0.369 → -0.312 | less accurate |
| Grammar | -0.043 → -0.032 | -0.360 → -0.308 | less accurate |
| Conventions | -0.086 → -0.036 | -0.348 → -0.247 | less accurate |

### averaged over 3 runs (300 essays)

| Score | r gap: plain → with condition | QWK gap: plain → with condition | QWK verdict with condition |
|---|---|---|---|
| Overall | -0.086 → -0.075 | -0.426 → -0.421 | less accurate |
| Cohesion | -0.026 → -0.009 | -0.286 → -0.284 | less accurate |
| Syntax | -0.076 → -0.065 | -0.363 → -0.358 | less accurate |
| Vocabulary | +0.045 → +0.046 | -0.330 → -0.329 | less accurate |
| Phraseology | -0.054 → -0.044 | -0.384 → -0.380 | less accurate |
| Grammar | -0.048 → -0.034 | -0.367 → -0.368 | less accurate |
| Conventions | -0.112 → -0.100 | -0.369 → -0.370 | less accurate |

### calibrated (all 2,518 essays; from rq1-report.md)

Overall QWK gap: plain -0.352 → registered fit -0.096, matched -0.075. Correlation is unchanged by calibration (a straight line).

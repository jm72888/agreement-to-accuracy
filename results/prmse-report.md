# PRMSE: accuracy in predicting the human true score (exploratory)

Built by scripts/analysis_prmse.py. Added 2026-12-12, after the RQ1 results were seen, so exploratory. PRMSE = 1 - MSE(score : true score) / var(true score), estimated from the two human ratings per essay (Haberman & Qian, 2007; Casabianca et al., 2023). It counts severity and scale use as error. Benchmark: a single human rater. Squared true-score r = the PRMSE after the best possible linear rescaling. 2,518 ELLIPSE test essays; 95% bootstrap interval of AI minus single human (2,000 draws).

## Overall score

| Judge | Single human | Raw AI | AI minus human (95% CI) | Registered calibration | AI minus human (95% CI) | Equated calibration | AI minus human (95% CI) | Squared true-score r (single human) | AI minus human (95% CI) |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.275 | -0.854 | -1.129 (-1.253 to -1.014) lower | 0.352 | +0.077 (+0.000 to +0.166) higher | -0.442 | -0.717 (-0.832 to -0.609) lower | 0.356 (0.581) | -0.225 (-0.267 to -0.178) lower |
| sonnet | 0.275 | -2.374 | -2.649 (-2.883 to -2.439) lower | 0.488 | +0.213 (+0.136 to +0.295) higher | 0.162 | -0.113 (-0.189 to -0.032) lower | 0.494 (0.581) | -0.087 (-0.131 to -0.041) lower |
| opus | 0.275 | -1.601 | -1.876 (-2.054 to -1.719) lower | 0.581 | +0.307 (+0.228 to +0.400) higher | 0.373 | +0.099 (+0.023 to +0.181) higher | 0.587 (0.581) | +0.006 (-0.038 to +0.055) no clear difference |
| fable | 0.275 | -0.189 | -0.464 (-0.557 to -0.374) lower | 0.598 | +0.324 (+0.246 to +0.417) higher | 0.225 | -0.049 (-0.130 to +0.035) no clear difference | 0.626 (0.581) | +0.045 (+0.000 to +0.094) higher |
| qwen | 0.275 | -0.768 | -1.042 (-1.163 to -0.935) lower | 0.438 | +0.164 (+0.081 to +0.250) higher | -0.129 | -0.404 (-0.501 to -0.307) lower | 0.441 (0.581) | -0.140 (-0.185 to -0.091) lower |

## All seven scores, raw AI scores: PRMSE (single human in brackets)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| haiku | -0.85 (0.27) lower | -0.94 (0.03) lower | -0.80 (0.01) lower | -3.17 (-0.14) lower | -4.00 (-0.02) lower | -3.65 (0.09) lower | -3.79 (0.06) lower |
| sonnet | -2.37 (0.27) lower | -1.76 (0.03) lower | -2.18 (0.01) lower | -4.47 (-0.14) lower | -2.76 (-0.02) lower | -2.12 (0.09) lower | -2.08 (0.06) lower |
| opus | -1.60 (0.27) lower | -1.00 (0.03) lower | -1.97 (0.01) lower | -2.53 (-0.14) lower | -1.93 (-0.02) lower | -2.62 (0.09) lower | -3.03 (0.06) lower |
| fable | -0.19 (0.27) lower | 0.20 (0.03) higher | -0.25 (0.01) lower | 0.02 (-0.14) higher | -0.19 (-0.02) lower | -0.34 (0.09) lower | -0.88 (0.06) lower |
| qwen | -0.77 (0.27) lower | -1.11 (0.03) lower | -1.41 (0.01) lower | -2.37 (-0.14) lower | -9.32 (-0.02) lower | -1.73 (0.09) lower | -1.36 (0.06) lower |

## All seven scores, equated calibration: AI minus single human

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| haiku | -0.717 | -0.683 | -0.510 | -0.521 | -0.947 | -1.246 | -0.805 |
| sonnet | -0.113 | -0.033 | +0.073 | +0.200 | +0.094 | -0.248 | -0.308 |
| opus | +0.099 | +0.162 | +0.335 | +0.437 | +0.338 | +0.140 | +0.107 |
| fable | -0.049 | +0.106 | +0.192 | +0.061 | +0.235 | +0.102 | +0.171 |
| qwen | -0.404 | -0.304 | -0.433 | -0.068 | -0.186 | -0.613 | -0.247 |

Reading: a single human rater's PRMSE is low because one rating carries a lot of error relative to the true-score variance. An AI above it predicts the true score better than one trained rater does, including its severity; below it, worse.

# RQ1 check on PERSUADE 2.0 (holistic score, 1-6)

Built by scripts/analysis_persuade.py. 500 independent essays from the test half, weighted back to the full set. The AI is compared with the final (adjudicated) score; the benchmark is the published agreement between two human graders before adjudication: weighted kappa 0.745, r 0.75 (Crossley et al., 2024 preprint). This slightly favours the AI (the final score is more reliable than one grader's). 95% bootstrap intervals, 2,000 draws.

| Judge | Usable | QWK (interval) | Linear kappa | r (interval) | QWK minus benchmark | r minus benchmark | Industry check (QWK) | Exact | Within 1 |
|---|---|---|---|---|---|---|---|---|---|
| sonnet | 500/500 | 0.593 (0.532 to 0.645) | 0.422 | 0.747 (0.696 to 0.791) | -0.152 | -0.003 | fail | 45% | 91% |
| haiku | 500/500 | 0.446 (0.386 to 0.505) | 0.308 | 0.622 (0.562 to 0.678) | -0.299 | -0.128 | fail | 41% | 86% |
| opus | 500/500 | 0.738 (0.696 to 0.773) | 0.566 | 0.824 (0.791 to 0.853) | -0.007 | +0.074 | pass | 54% | 97% |
| fable | 500/500 | 0.796 (0.757 to 0.829) | 0.636 | 0.834 (0.797 to 0.866) | +0.051 | +0.084 | pass | 59% | 99% |
| qwen | 500/500 | 0.535 (0.475 to 0.588) | 0.345 | 0.621 (0.562 to 0.674) | -0.210 | -0.129 | fail | 38% | 93% |

Reading the intervals: when the whole QWK or r interval sits below the benchmark, the AI agrees with the final score less well than two human graders agree with each other, even with the comparison tilted in its favour.

## Scale use (weighted)

| Judge | Mean (human mean) | Share 1 / 2 / 3 / 4 / 5 / 6 |
|---|---|---|
| sonnet | 3.07 (3.53) | 0% / 19% / 57% / 21% / 2% / 0% |
| haiku | 3.08 (3.53) | 0% / 13% / 66% / 21% / 0% / 0% |
| opus | 3.21 (3.53) | 1% / 19% / 45% / 31% / 5% / 0% |
| fable | 3.34 (3.53) | 1% / 17% / 40% / 32% / 9% / 0% |
| qwen | 3.63 (3.53) | 0% / 3% / 37% / 52% / 7% / 0% |
| human (final score) | | 0% / 22% / 28% / 27% / 18% / 4% |

Unweighted QWK (the 500 essays as drawn, for reference): sonnet 0.596, haiku 0.470, opus 0.721, fable 0.788, qwen 0.552.

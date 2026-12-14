# Pilot report (50 training essays)

Pipeline check, not a result: 50 essays is too few for conclusions. Built by scripts/pilot_report.py.

## Overall score

| Judge | Scored | Cost per essay | AI mean (SD) | Human mean (SD) | r with final score | Exact match with one grader: AI / human-human | QWK with one grader: AI / human-human | Mean r, all 7 scores |
|---|---|---|---|---|---|---|---|---|
| sonnet | 50 | $0.0012 | 2.18 (0.39) | 3.09 (0.74) | 0.49 | 27% / 54% | 0.16 / 0.58 | 0.50 |
| haiku | 50 | $0.0001 | 2.52 (0.50) | 3.09 (0.74) | 0.41 | 39% / 54% | 0.24 / 0.58 | 0.38 |
| opus | 50 | $0.0025 | 2.30 (0.51) | 3.09 (0.74) | 0.65 | 31% / 54% | 0.30 / 0.58 | 0.67 |
| fable | 50 | $0.0046 | 2.72 (0.64) | 3.09 (0.74) | 0.69 | 52% / 54% | 0.53 / 0.58 | 0.64 |
| qwen | 50 | $0.0000 | 2.56 (0.54) | 3.09 (0.74) | 0.71 | 42% / 54% | 0.45 / 0.58 | 0.57 |

## Average score by dimension (AI minus human final score)

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | -0.91 | -0.81 | -0.83 | -1.02 | -0.95 | -0.75 | -0.74 |
| haiku | -0.57 | -0.53 | -0.49 | -0.78 | -1.09 | -0.95 | -0.98 |
| opus | -0.79 | -0.63 | -0.79 | -0.78 | -0.89 | -0.77 | -0.94 |
| fable | -0.37 | -0.27 | -0.29 | -0.22 | -0.35 | -0.41 | -0.54 |
| qwen | -0.53 | -0.61 | -0.53 | -0.72 | -1.65 | -0.53 | -0.58 |

## Correlation with the final score, by dimension

| Judge | Overall | Cohesion | Syntax | Vocabulary | Phraseology | Grammar | Conventions |
|---|---|---|---|---|---|---|---|
| sonnet | 0.49 | 0.46 | 0.50 | 0.41 | 0.45 | 0.56 | 0.62 |
| haiku | 0.41 | 0.47 | 0.41 | 0.26 | 0.31 | 0.28 | 0.55 |
| opus | 0.65 | 0.65 | 0.70 | 0.72 | 0.63 | 0.67 | 0.66 |
| fable | 0.69 | 0.61 | 0.63 | 0.56 | 0.59 | 0.66 | 0.70 |
| qwen | 0.71 | 0.57 | 0.64 | 0.54 | 0.48 | 0.51 | 0.52 |

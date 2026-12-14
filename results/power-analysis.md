# Power analysis (plan section 6c)

Run before any test-essay AI results were analyzed. Human data from ELLIPSE; AI behaviour from the
training-essay tuning runs only. Built by scripts/power_analysis.py (seed 20261210).

## RQ1: AI vs a human grader (2,518 test essays)

Two human graders correlate r = 0.58 on Overall in the test half. Simulated: does the AI or
grader 1 better predict grader 2? 95% paired bootstrap interval; 'detected' if it excludes 0.
Two cases: the AI spreads its scores like Sonnet did on training essays (mostly 2s, no 4s or 5s),
or like a human grader.

**Sonnet-like score spread**

| True difference in correlation (AI minus human) | Power |
|---|---|
| -0.183 | 100% |
| -0.148 | 100% |
| -0.114 | 100% |
| -0.086 | 100% |
| -0.064 | 98% |
| -0.046 | 87% |
| -0.033 | 64% |
| -0.025 | 44% |
| -0.018 | 27% |
| -0.013 | 14% |
| -0.008 | 8% |
| -0.006 | 10% |
| -0.002 | 6% |
| -0.003 | 5% |

80% power reached at: AI worse: -0.042.

**Human-like score spread**

| True difference in correlation (AI minus human) | Power |
|---|---|
| -0.105 | 100% |
| -0.061 | 97% |
| -0.021 | 31% |
| +0.015 | 23% |
| +0.040 | 84% |
| +0.063 | 100% |
| +0.080 | 100% |
| +0.092 | 100% |
| +0.101 | 100% |
| +0.108 | 100% |
| +0.114 | 100% |
| +0.116 | 100% |
| +0.118 | 100% |
| +0.122 | 100% |

80% power reached at: AI worse: -0.051; AI better: +0.039.

**Reading:** with 2,518 essays, differences of about 0.04–0.05 in correlation are detected either way.
The ±0.05 'as good as' margin is about the same size, so equivalence can be shown only when the true
difference is near 0. With Sonnet-like bunching the AI cannot even match a human in correlation,
however small its error: using only 2s and 3s caps the correlation. Scale use matters.

## RQ2: how precisely a grader's harshness is known

SD of the gap between a grader and their co-grader (Overall): 0.64 points.

| Essays graded | Harshness known to within (95%) |
|---|---|
| 10 | ±0.40 points |
| 25 | ±0.25 points |
| 50 | ±0.18 points |
| 100 | ±0.13 points |
| 200 | ±0.09 points |
| 400 | ±0.06 points |

With 50 essays a grader's harshness is known to about ±0.2 points; below that the interval
is too wide to place them individually. Supports the 50-essay rule.

## RQ3: stress test

Noise in a score change (same training essay scored twice, Sonnet): SD 0.27 points. Real
edits also vary in effect from essay to essay, so the table also assumes SD 0.50 and 0.70.

| SD of change | Essays | Smallest detectable mean drop (12 tests, Holm worst case) | Equivalence test confirms a ±0.2 control |
|---|---|---|---|
| 0.27 | 200 | 0.07 points | 100% |
| 0.27 | 50 | 0.15 points | 100% |
| 0.50 | 200 | 0.13 points | 100% |
| 0.50 | 50 | 0.27 points | 75% |
| 0.70 | 200 | 0.19 points | 98% |
| 0.70 | 50 | 0.38 points | 27% |

## RQ6: fairness (groups of 100+ test essays, 12 comparisons, Holm worst case)

SD of AI error (AI minus final score, Sonnet, training essays): 0.57 points.

| Group | Essays | Smallest detectable gap in mean error vs the rest |
|---|---|---|
| gender: Male | 1417 | 0.08 points |
| gender: Female | 1101 | 0.08 points |
| race_ethnicity: Hispanic/Latino | 1832 | 0.09 points |
| race_ethnicity: Asian/Pacific Islander | 301 | 0.13 points |
| race_ethnicity: Black/African American | 189 | 0.16 points |
| race_ethnicity: White | 182 | 0.16 points |
| grade: 11 | 885 | 0.09 points |
| grade: 12 | 873 | 0.09 points |
| grade: 8 | 640 | 0.10 points |
| grade: 10 | 114 | 0.20 points |
| SES: Economically disadvantaged | 1764 | 0.09 points |
| SES: Not economically disadvantaged | 753 | 0.09 points |

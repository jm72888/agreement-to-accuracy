# RQ6 results: fairness

Built by scripts/analysis_rq6.py. The measure is each judge's error by group (not the group's average score), at the same true score. Gap in points on the 1-5 scale: positive = the AI scores this group higher, relative to the graders, than other students with the same true score.

## ELLIPSE, Overall score: group gap in points (* = significant after Holm; ✗ = bigger than 90% of individual graders' gaps)

| Group | Test essays | sonnet | haiku | opus | fable | qwen | Human graders: median / 90th percentile of absolute gap (graders) |
|---|---|---|---|---|---|---|---|
| gender: Male | 1417 | -0.02 | -0.01 | -0.03 | -0.01 | -0.03 | 0.04 / 0.10 (24) |
| gender: Female | 1101 | +0.02 | +0.01 | +0.03 | +0.01 | +0.03 | 0.04 / 0.10 (24) |
| race_ethnicity: Hispanic/Latino | 1832 | -0.02 | -0.02 | -0.05 | -0.05 | +0.00 | 0.04 / 0.10 (23) |
| race_ethnicity: Asian/Pacific Islander | 301 | +0.01 | +0.04 | +0.03 | +0.05 | -0.01 | 0.06 / 0.14 (19) |
| race_ethnicity: Black/African American | 189 | -0.01 | +0.02 | +0.02 | +0.01 | +0.02 | 0.04 / 0.10 (15) |
| race_ethnicity: White | 182 | +0.05 | -0.00 | +0.08 | +0.04 | +0.00 | 0.05 / 0.09 (14) |
| SES: Economically disadvantaged | 1764 | -0.01 | -0.02 | -0.02 | -0.02 | -0.05 | 0.03 / 0.12 (22) |
| SES: Not economically disadvantaged | 753 | +0.01 | +0.01 | +0.02 | +0.02 | +0.05 | 0.03 / 0.12 (22) |
| grade: 8 | 640 | -0.03 | +0.01 | -0.08* | -0.01 | -0.09* | 0.06 / 0.16 (21) |
| grade: 10 | 114 | -0.04 | -0.11 | -0.09 | -0.14* | -0.07 | 0.08 / 0.15 (8) |
| grade: 11 | 885 | +0.04 | -0.01 | +0.08* | +0.04 | +0.05 | 0.05 / 0.14 (23) |
| grade: 12 | 873 | -0.01 | +0.02 | +0.01 | -0.01 | +0.04 | 0.08 / 0.20 (22) |

| Judge | Groups where H6 holds (of 12) | Groups with a significant gap after Holm |
|---|---|---|
| sonnet | 12 | none |
| haiku | 12 | none |
| opus | 12 | grade: 8 -0.08, grade: 11 +0.08 |
| fable | 12 | grade: 10 -0.14 |
| qwen | 12 | grade: 8 -0.09 |

Human reference: each grader's own gap, from their score minus the other grader's, on every essay they graded (train and test), controlling for the essay's ability built from the other grader. A grader needs 30+ essays inside and outside the group.

## PERSUADE check: group gap in points (AI minus final score, weighted, controlling for the final score; * = significant after Holm)

Descriptive only: no individual grader scores, so no human comparison, and a single final score only partly controls for real level differences.

| Group | Essays in sample | sonnet | haiku | opus | fable | qwen |
|---|---|---|---|---|---|---|
| ell_status: Yes | 103 | -0.27* | -0.18* | -0.45* | -0.33* | -0.39* |
| ell_status: No | 372 | +0.27* | +0.18* | +0.45* | +0.33* | +0.39* |
| student_disability_status: Identified as having disability | 170 | -0.15* | -0.13 | -0.10 | -0.11 | -0.21* |
| student_disability_status: Not identified as having disability | 305 | +0.15* | +0.13 | +0.10 | +0.11 | +0.21* |
| gender: M | 262 | -0.09 | -0.05 | -0.05 | -0.15* | -0.02 |
| gender: F | 238 | +0.09 | +0.05 | +0.05 | +0.15* | +0.02 |
| race_ethnicity: White | 187 | +0.00 | -0.03 | +0.09 | +0.07 | +0.07 |
| race_ethnicity: Hispanic/Latino | 143 | -0.04 | +0.02 | -0.06 | -0.13 | -0.12 |
| race_ethnicity: Black/African American | 106 | -0.11 | -0.06 | -0.09 | -0.13 | -0.10 |
| economically_disadvantaged: Economically disadvantaged | 209 | -0.09 | -0.19* | -0.15 | -0.18* | -0.25* |
| economically_disadvantaged: Not economically disadvantaged | 263 | +0.09 | +0.19* | +0.15 | +0.18* | +0.25* |

### Sensitivity (exploratory): the same PERSUADE gaps corrected for error in the final score

Controlling for a score that has measurement error under-corrects for real level differences between groups, which can make a lower-scoring group look under-scored. This corrects for that, assuming the final score's reliability is .86 (two graders, Spearman-Brown from r = .75) or .75 (one grader; bigger correction).

| Group | sonnet: as run / rel .86 / rel .75 | haiku: as run / rel .86 / rel .75 | opus: as run / rel .86 / rel .75 | fable: as run / rel .86 / rel .75 | qwen: as run / rel .86 / rel .75 |
|---|---|---|---|---|---|
| ell_status: Yes | -0.27 / -0.23 / -0.19 | -0.18 / -0.16 / -0.13 | -0.45 / -0.40 / -0.35 | -0.33 / -0.28 / -0.22 | -0.39 / -0.36 / -0.33 |
| student_disability_status: Identified as having disability | -0.15 / -0.13 / -0.11 | -0.13 / -0.11 / -0.10 | -0.10 / -0.08 / -0.06 | -0.11 / -0.09 / -0.06 | -0.21 / -0.20 / -0.19 |
| gender: M | -0.09 / -0.07 / -0.05 | -0.05 / -0.03 / -0.01 | -0.05 / -0.02 / +0.01 | -0.15 / -0.12 / -0.08 | -0.02 / -0.00 / +0.02 |
| race_ethnicity: Hispanic/Latino | -0.04 / -0.01 / +0.03 | +0.02 / +0.05 / +0.07 | -0.06 / -0.01 / +0.04 | -0.13 / -0.07 / -0.02 | -0.12 / -0.09 / -0.06 |
| race_ethnicity: Black/African American | -0.11 / -0.09 / -0.07 | -0.06 / -0.05 / -0.04 | -0.09 / -0.06 / -0.04 | -0.13 / -0.11 / -0.08 | -0.10 / -0.09 / -0.07 |
| economically_disadvantaged: Economically disadvantaged | -0.09 / -0.04 / +0.01 | -0.19 / -0.16 / -0.12 | -0.15 / -0.08 / -0.02 | -0.18 / -0.11 / -0.03 | -0.25 / -0.21 / -0.17 |

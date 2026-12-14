# RQ5 results: telling the skills apart (halo)

Built by scripts/analysis_rq5.py. 2,518 test essays, the six skill scores.

| Judge | Halo: mean r among its six skills | Same skill r with graders | Other skills r with graders | Specificity margin | Profile r with one grader | AI minus human (95% interval) |
|---|---|---|---|---|---|---|
| single grader (vs the other grader) | 0.57 | 0.50 | 0.45 | 0.051 | 0.140 | |
| sonnet | 0.71 | 0.54 | 0.50 | 0.046 | 0.122 | -0.018 (-0.038 to +0.001) |
| haiku | 0.45 | 0.38 | 0.34 | 0.044 | 0.088 | -0.051 (-0.072 to -0.031) |
| opus | 0.69 | 0.61 | 0.55 | 0.053 | 0.165 | +0.026 (+0.007 to +0.044) |
| fable | 0.72 | 0.62 | 0.57 | 0.052 | 0.183 | +0.043 (+0.024 to +0.061) |
| qwen | 0.90 | 0.51 | 0.50 | 0.011 | 0.028 | -0.112 (-0.133 to -0.092) |

How to read it:
- Halo: higher means the judge's skill scores rise and fall together more.
- Specificity margin: how much more the judge's score for a skill tracks the graders' score for that same skill than their scores for the other skills. Near 0 = it can't tell the skills apart. For the AI, the target is the graders' average; for the human, the other single grader (a noisier target, so the human's margin is if anything understated).
- Profile r: after taking out each essay's overall level, do the judge's strengths and weaknesses match a grader's? AI and human are both compared with a single grader here, so the interval is a fair test.

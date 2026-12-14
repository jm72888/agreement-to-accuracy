# Prompt tuning report (300 training essays)

Built by scripts/tuning_report.py. Rule fixed in process.md before the runs.

| Run | Scored | Mean QWK, 7 scores | Overall QWK | Overall r | Overall bias | Mean bias, 7 | Cost |
|---|---|---|---|---|---|---|---|
| tune-sonnet-v1-low | 300 | 0.201 | 0.19 | 0.52 | -0.88 | -0.87 | $0.31 |
| tune-sonnet-v1-high | 300 | 0.184 | 0.18 | 0.51 | -0.89 | -0.89 | $0.32 |
| tune-sonnet-v2-low | 300 | 0.207 | 0.21 | 0.55 | -0.87 | -0.87 | $0.32 |
| tune-sonnet-v2-high | 300 | 0.197 | 0.22 | 0.55 | -0.86 | -0.88 | $0.31 |
| tune-haiku-v1-low | 300 | 0.201 | 0.33 | 0.53 | -0.53 | -0.78 | $0.02 |
| tune-haiku-v1-high | 300 | 0.178 | 0.29 | 0.50 | -0.58 | -0.82 | $0.02 |
| tune-haiku-v2-low | 300 | 0.175 | 0.28 | 0.50 | -0.61 | -0.83 | $0.02 |
| tune-haiku-v2-high | 300 | 0.156 | 0.25 | 0.44 | -0.58 | -0.83 | $0.02 |

Two human graders with each other, same essays: mean QWK 0.533.

**Decision by the rule:** wording main-v1; Sonnet effort low; Haiku effort low. Opus and Fable stay at low effort.

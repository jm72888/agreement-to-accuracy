# English-learner follow-up (exploratory)

Built by scripts/persuade_el_followup.py (analysis-plan.md, RQ6, added 2026-12-11). Gap = AI minus human final score for English learners vs others at the same final score, in points on the 1–6 scale (negative = the AI scores English learners lower). ± = 95% interval.

## Part 1: more essays

Training-half sample: 177 English learners, 350 others. Test half (as in RQ6): 103 and 372.

| Judge | Test half | Training half | Both halves | Both, corrected for score error |
|---|---|---|---|---|
| Sonnet | -0.27 (± 0.10) | -0.31 (± 0.09) | -0.30 (± 0.07) | -0.24 |
| Haiku | -0.18 (± 0.11) | -0.25 (± 0.09) | -0.23 (± 0.07) | -0.19 |
| Opus | -0.45 (± 0.11) | -0.34 (± 0.10) | -0.38 (± 0.07) | -0.31 |
| Fable | -0.33 (± 0.12) | -0.26 (± 0.10) | -0.29 (± 0.08) | -0.21 |
| Qwen | -0.39 (± 0.11) | -0.42 (± 0.09) | -0.40 (± 0.07) | -0.36 |

### Both halves: AI minus final score at each level, English learners vs others

| Judge | Score 2 (EL 67) | Score 3 (EL 112) | Score 4 (EL 73) | Score 5 (EL 14) |
|---|---|---|---|---|
| Sonnet | +0.18 vs +0.44 | -0.47 vs -0.18 | -1.04 vs -0.76 | -1.86 vs -1.23 |
| Haiku | +0.61 vs +0.66 | -0.33 vs -0.10 | -1.01 vs -0.73 | -1.86 vs -1.42 |
| Opus | +0.12 vs +0.36 | -0.50 vs -0.14 | -1.01 vs -0.54 | -1.57 vs -0.91 |
| Fable | +0.21 vs +0.33 | -0.33 vs -0.02 | -0.74 vs -0.35 | -1.14 vs -0.64 |
| Qwen | +0.84 vs +1.04 | +0.12 vs +0.50 | -0.64 vs -0.10 | -1.43 vs -0.85 |

## Part 2: fix-the-errors test

475 test-half essays corrected by Sonnet 5.5 (103 English learners). Flagged corrections: 7 (see results/persuade-fix-check.md).

| Judge | Gap, originals | Gap, corrected | Change | Share of gap closed | Corrected, flagged left out | Score lift from correcting: EL / others |
|---|---|---|---|---|---|---|
| Sonnet | -0.27 | -0.27 | +0.01 (-0.09 to +0.10) | 2% (-43% to 33%) | -0.26 | +0.18 / +0.18 |
| Haiku | -0.18 | -0.13 | +0.06 (-0.06 to +0.16) | 30% (-47% to 83%) | -0.13 | +0.22 / +0.19 |
| Opus | -0.45 | -0.29 | +0.16 (+0.05 to +0.27) | 35% (13% to 58%) | -0.29 | +0.40 / +0.22 |
| Fable | -0.33 | -0.22 | +0.11 (+0.01 to +0.21) | 33% (4% to 61%) | -0.22 | +0.32 / +0.23 |
| Qwen | -0.39 | -0.30 | +0.09 (-0.02 to +0.21) | 24% (-6% to 49%) | -0.29 | +0.41 / +0.33 |

Gap on the originals here uses the same 475 essays as RQ6 (unknown status left out), so it matches RQ6.


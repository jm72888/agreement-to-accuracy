# Sampling report

Seed 20261210. Built by scripts/prepare_samples.py.

- Essays after data rules: 6,330 (138 flagged for identifying information left out)
- Test half usable: 2,518; training half usable: 3,812
- Graders in the data: 27

| Sample | Essays | Low / middle / high | Graders present |
|---|---|---|---|
| Main (test, every usable essay) | 2,518 | 228 / 2223 / 67 | 27 |
| Original 1,500 draw | 1,500 | 228 / 1205 / 67 | 27 |
| Core set | 500 | 100 / 333 / 67 | 27 |
| Repeat runs | 300 | 51 / 210 / 39 | 27 |
| Repeat runs, every judge | 100 | 24 / 64 / 12 | 26 |
| Memory check | 100 | 3 / 83 / 14 | 24 |
| Stress-test originals (train) | 200 | 0 / 200 / 0 | 26 |
| Stress test, core 50 | 50 | 0 / 50 / 0 | 25 |
| Pilot (train) | 50 | 3 / 45 / 2 | 24 |
| Tuning (train) | 300 | 35 / 257 / 8 | 26 |
| Calibration (train) | 100 | 12 / 81 / 7 | 23 |
| Memory check (train) | 100 | 8 / 90 / 2 | 26 |

Bands: low = Overall 2.0 and below, high = 4.5 and above (final two-grader average).
The main and core samples include every high-scoring test essay and extra low-scoring ones;
Since 2026-12-10 the main sample is every usable test essay, so it needs no weights; the core set
keeps its weight column (core_weight) because it over-represents high and low essays.

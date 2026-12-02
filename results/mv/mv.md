# Multi-view conditioning (TRELLIS, two input views)

M = V + P renders (both show the edit, two angles), N = V + O renders (edit view plus the far side). Single-view V/P/O/C of the same objects and seeds beside them. v2 region score: 1 = built the edit as shown, 0 = typical part. PDRn: 0 = copy of the image, 1 = typical object. Mean [95 % CI] over objects, seeds averaged; cells with < 5 objects left out.

| Set | n | v2 V | v2 M (V+P) | v2 P | v2 N (V+O) | v2 O | v2 C | PDRn V / M / N / O |
|---|---|---|---|---|---|---|---|---|
| chair_3leg | 20 | 0.99 [0.98, 1.01] | 0.99 [0.98, 1.01] | - | 0.97 [0.93, 1.00] | 0.36 [0.19, 0.53] | 0.15 [0.06, 0.26] | 0.22 / 0.21 / 0.22 / 0.59 |
| fiveleg_b | 30 | 0.63 [0.52, 0.73] | 0.71 [0.60, 0.80] | - | 0.65 [0.54, 0.75] | 0.04 [0.01, 0.07] | -0.00 [-0.01, 0.02] | 0.34 / 0.30 / 0.33 / 0.66 |
| shortleg_b | 36 | 0.61 [0.49, 0.72] | 0.52 [0.40, 0.65] | - | 0.54 [0.43, 0.65] | 0.35 [0.22, 0.50] | 0.08 [0.05, 0.12] | 0.64 / 0.65 / 0.68 / 0.75 |
| table_3leg | 18 | 0.94 [0.87, 0.99] | 0.93 [0.85, 0.98] | - | 0.82 [0.65, 0.96] | 0.35 [0.17, 0.56] | 0.25 [0.14, 0.39] | 0.24 / 0.28 / 0.32 / 0.56 |
| table_shortleg | 12 | 0.88 [0.79, 0.97] | 0.85 [0.68, 0.98] | - | 0.75 [0.59, 0.92] | 0.48 [0.26, 0.71] | 0.26 [0.09, 0.45] | 0.23 / 0.25 / 0.28 / 0.52 |

Paired differences (mean over sets with both cells). M - V: does a second evidence view help beyond one? N - V: does adding the far side pull the output back toward the prior? N - O: does the evidence view rescue a hidden-view case?

- M - V: -0.01 (median -0.01, 2/5 sets positive)
- N - V: -0.06 (median -0.07, 1/5 sets positive)
- N - O: +0.43 (median +0.47, 5/5 sets positive)

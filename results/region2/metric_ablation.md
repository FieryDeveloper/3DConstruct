# Scoring ablation: what each design choice does (29 Nov 2026)

Made by `scripts/metric_ablation.py` on existing outputs. Every cell: V / O / C, mean over objects, on the "1 = followed the image" direction. A good score puts V high, C near 0, and gives perfect copies 1 / 0. Rows: **final** = v2 calibrated, 2 % threshold, removal outputs gated at 3 % alignment error; each other row drops one choice.

## Chair, 5th leg (`fiveleg_b`, added part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.86 / 0.04 / 0.01 | 0.63 / 0.04 / -0.00 |
| no per-object calibration (raw coverage) | 0.87 / 0.07 / 0.04 | 0.65 / 0.07 / 0.03 |
| threshold 1 % | 0.63 / 0.02 / 0.00 | 0.39 / 0.02 / 0.00 |
| threshold 3 % | 0.92 / 0.05 / 0.01 | 0.76 / 0.04 / -0.01 |
| 2D silhouettes instead of 3D (Metric B) | 0.89 / 0.15 / 0.09 | 0.80 / 0.26 / 0.12 |
| v1 alignment (shared geometry only), raw | 0.57 / 0.06 / 0.04 | 0.37 / 0.06 / 0.03 |
| old region metric (separate alignment per reference), raw | 0.88 / 0.09 / 0.05 | 0.62 / 0.07 / 0.04 |
| old whole-object PDR, normalized (1 - PDRn) | 0.69 / 0.29 / 0.24 | 0.66 / 0.34 / 0.29 |

## Table, 5th leg (`table_5leg`, added part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.90 / 0.00 / 0.01 | 0.69 / 0.02 / -0.01 |
| no per-object calibration (raw coverage) | 0.91 / 0.03 / 0.03 | 0.69 / 0.04 / 0.01 |
| threshold 1 % | 0.69 / 0.00 / 0.00 | 0.42 / 0.01 / -0.00 |
| threshold 3 % | 0.97 / -0.00 / 0.01 | 0.81 / 0.01 / -0.02 |
| 2D silhouettes instead of 3D (Metric B) | 0.93 / 0.06 / 0.05 | 0.76 / 0.10 / 0.04 |
| v1 alignment (shared geometry only), raw | 0.47 / 0.03 / 0.03 | 0.32 / 0.02 / 0.01 |
| old region metric (separate alignment per reference), raw | 0.89 / 0.03 / 0.03 | 0.65 / 0.04 / 0.01 |
| old whole-object PDR, normalized (1 - PDRn) | 0.65 / 0.16 / 0.16 | 0.59 / 0.22 / 0.19 |

## Bottle, 2nd neck (`bottle_2neck`, added part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.93 / 0.02 / 0.01 | 0.70 / 0.10 / 0.02 |
| no per-object calibration (raw coverage) | 0.93 / 0.05 / 0.04 | 0.71 / 0.13 / 0.04 |
| threshold 1 % | 0.79 / 0.01 / 0.00 | 0.57 / 0.06 / 0.01 |
| threshold 3 % | 0.98 / 0.03 / 0.01 | 0.74 / 0.12 / 0.01 |
| 2D silhouettes instead of 3D (Metric B) | 0.96 / 0.07 / 0.02 | 0.84 / 0.21 / 0.04 |
| v1 alignment (shared geometry only), raw | 0.16 / 0.04 / 0.04 | 0.13 / 0.06 / 0.04 |
| old region metric (separate alignment per reference), raw | 0.93 / 0.08 / 0.04 | 0.73 / 0.11 / 0.04 |
| old whole-object PDR, normalized (1 - PDRn) | 0.81 / 0.20 / 0.15 | 0.66 / 0.32 / 0.18 |

## Faucet, 2nd spout (`faucet_2spout`, added part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.68 / 0.24 / 0.01 | 0.34 / 0.22 / 0.06 |
| no per-object calibration (raw coverage) | 0.68 / 0.25 / 0.02 | 0.35 / 0.23 / 0.07 |
| threshold 1 % | 0.45 / 0.15 / 0.01 | 0.17 / 0.12 / 0.03 |
| threshold 3 % | 0.77 / 0.28 / 0.01 | 0.48 / 0.30 / 0.06 |
| 2D silhouettes instead of 3D (Metric B) | 0.87 / 0.36 / 0.04 | 0.54 / 0.47 / 0.12 |
| v1 alignment (shared geometry only), raw | 0.06 / 0.08 / 0.02 | 0.01 / 0.01 / 0.03 |
| old region metric (separate alignment per reference), raw | 0.78 / 0.42 / 0.23 | 0.49 / 0.32 / 0.36 |
| old whole-object PDR, normalized (1 - PDRn) | 0.76 / 0.38 / 0.20 | 0.67 / 0.61 / 0.42 |

## Chair, leg removed (`chair_3leg`, removed / shortened part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 1.00 / 0.21 / 0.09 | 0.99 / 0.26 / 0.15 |
| no alignment gate | 1.00 / 0.21 / 0.09 | 0.99 / 0.36 / 0.15 |
| no per-object calibration (raw coverage) | 0.98 / 0.21 / 0.09 | 0.97 / 0.25 / 0.15 |
| threshold 1 % | 1.00 / 0.40 / 0.31 | 0.99 / 0.52 / 0.39 |
| threshold 3 % | 1.01 / 0.15 / 0.05 | 1.00 / 0.16 / 0.09 |
| 2D silhouettes instead of 3D (Metric B) | 0.97 / 0.18 / 0.11 | 0.94 / 0.32 / 0.17 |
| v1 alignment (shared geometry only), raw | 0.98 / 0.58 / 0.52 | 0.98 / 0.68 / 0.55 |
| old region metric (separate alignment per reference), raw | 0.97 / 0.20 / 0.12 | 0.97 / 0.40 / 0.20 |
| old whole-object PDR, normalized (1 - PDRn) | 0.80 / 0.39 / 0.29 | 0.78 / 0.41 / 0.31 |

## Table, leg removed (`table_3leg`, removed / shortened part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.98 / 0.24 / 0.03 | 0.93 / 0.31 / 0.24 |
| no alignment gate | 0.98 / 0.24 / 0.06 | 0.94 / 0.35 / 0.25 |
| no per-object calibration (raw coverage) | 0.94 / 0.25 / 0.05 | 0.89 / 0.32 / 0.25 |
| threshold 1 % | 1.00 / 0.48 / 0.23 | 0.97 / 0.66 / 0.55 |
| threshold 3 % | 0.98 / 0.18 / 0.00 | 0.92 / 0.21 / 0.14 |
| 2D silhouettes instead of 3D (Metric B) | 0.96 / 0.19 / 0.05 | 0.91 / 0.32 / 0.24 |
| v1 alignment (shared geometry only), raw | 0.94 / 0.67 / 0.55 | 0.92 / 0.71 / 0.66 |
| old region metric (separate alignment per reference), raw | 0.62 / 0.20 / 0.11 | 0.75 / 0.39 / 0.32 |
| old whole-object PDR, normalized (1 - PDRn) | 0.86 / 0.33 / 0.22 | 0.76 / 0.44 / 0.39 |

## Chair, leg shortened (`shortleg`, removed / shortened part)

| Variant | Hunyuan | TRELLIS |
|---|---|---|
| **final** | 0.73 / 0.24 / 0.02 | 0.61 / 0.27 / 0.13 |
| no alignment gate | 0.73 / 0.24 / 0.02 | 0.64 / 0.52 / 0.23 |
| no per-object calibration (raw coverage) | 0.65 / 0.20 / 0.02 | 0.53 / 0.24 / 0.11 |
| threshold 1 % | 0.83 / 0.47 / 0.25 | 0.72 / 0.49 / 0.34 |
| threshold 3 % | 0.76 / 0.14 / 0.00 | 0.51 / 0.21 / 0.03 |
| 2D silhouettes instead of 3D (Metric B) | 0.77 / 0.13 / 0.09 | 0.62 / 0.34 / 0.21 |
| v1 alignment (shared geometry only), raw | 0.65 / 0.24 / 0.08 | 0.57 / 0.48 / 0.24 |
| old region metric (separate alignment per reference), raw | 0.56 / 0.20 / 0.02 | 0.53 / 0.48 / 0.25 |
| old whole-object PDR, normalized (1 - PDRn) | 0.54 / 0.25 / 0.23 | 0.46 / 0.36 / 0.22 |
## Reading
- **Alignment is the choice that matters.** Fitting only to the shared geometry (v1) collapses visible added parts: bottle 2nd neck Hunyuan V 0.16 (final 0.93), faucet 2nd spout 0.06 (0.68). That is why v1 failed the perfect-copy check.
- **Whole-object PDR compresses the scale.** The typical object never reaches 0 (C 0.15 to 0.42) and V tops out at 0.65 to 0.86, so V-vs-C gaps shrink by about half and look like partial prior use.
- **Per-object calibration changes little on added parts** (perfect copies already score ~1 / ~0) and up to 0.08 on shortened legs.
- **The alignment gate matters only for removals with poor fits:** TRELLIS shortened leg O 0.52 -> 0.27, chair leg removed O 0.36 -> 0.26.
- **Threshold** moves absolute values (5th chair leg Hunyuan V 0.63 / 0.86 / 0.92 at 1 / 2 / 3 %) but never the ordering V > O, C.
- **2D silhouettes (Metric B)** agree on V; they read hidden and baseline views higher (0.05 to 0.26 more), consistent with junk scoring ~0.5 in 2D.
- The old region metric (separate alignment to each reference) is close to final on added parts but off on the faucet baseline (C 0.23 vs 0.01) and the visibly removed table leg (V 0.62 vs 0.98): the source of the "38 % repaired" claim.

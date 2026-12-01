# Metric A v2: calibrated anomaly-region score (29 Nov 2026)

Made by `scripts/score_region.py` (v2) via `scripts/score_region.sbatch`, job 5413748 (30 sets, 15,806 rows incl. perfect-copy rows, 0 errors). Table made by `scripts/region2_table.py`.

**Scale:** per object, 1 = the output matches the edited object on the edited part (followed the image), 0 = it matches the normal object (prior). Calibrated with perfect copies of each version: norm = (score - copy_normal) / (copy_edited - copy_normal), kept only where that gap >= 0.5. Distance threshold 2% of object size. Mean over objects, seeds averaged within object.

**Region:** `evidence_kept` = share of the added part (edited-only surface) the output covers; `prior_fill` = share of the removed part (normal-only surface) the output covers, flipped by the calibration so 1 still means "followed the image".

**Alignment:** each output is aligned separately to the edited and to the normal object (24 poses x 4 scales, bbox centres matched, rigid ICP, then scaled ICP if it fits better); the better fit is kept. Earlier versions failed the perfect-copy check (v1: copy of the edited bottle_2neck scored 0.20).

Cells: TripoSR / TRELLIS / Hunyuan3D-2mini. "n obj" = objects per V/P/O/C cell. "copies" = mean raw score of a perfect copy of the edited / normal object (should be ~1 / ~0 for evidence_kept, ~0 / ~1 for prior_fill). Cells with n = 1-3 are not reportable. Values outside [0, 1] are noise around the copy references.

**Caveat for removals / shortenings (`prior_fill` rows):** a model that leaves hidden geometry out in general also scores "followed the image" at O. Compare O with that model's C.

| Set | Region | objs passing copy check | V | P | O | C | n obj V/P/O/C | copies (edited / normal) |
|---|---|---|---|---|---|---|---|---|
| pilot | evidence_kept | 20/20 | 0.89 / 0.80 / 0.91 | 0.76 / 0.75 / 0.86 | 0.07 / 0.06 / 0.01 | 0.02 / 0.01 / 0.01 | 20/20/20/20 | 1.00 / 0.01 |
| partnet | evidence_kept | 20/20 | 0.73 / 0.80 / 0.91 | 0.53 / 0.57 / 0.86 | 0.06 / 0.04 / 0.11 | 0.01 / 0.01 / 0.01 | 19/20/20/19 | 1.00 / 0.03 |
| fiveleg_b | evidence_kept | 30/30 | 0.76 / 0.63 / 0.86 | 0.53 / 0.40 / 0.72 | 0.04 / 0.04 / 0.04 | 0.01 / -0.00 / 0.01 | 30/30/30/30 | 1.00 / 0.03 |
| chair_3leg | prior_fill | 20/20 | 0.99 / 0.99 / 1.00 | 0.92 / 0.93 / 0.82 | 0.57 / 0.36 / 0.21 | 0.17 / 0.15 / 0.09 | 20/20/19/20 | 0.02 / 1.00 |
| chair_fatleg | evidence_kept | 19/20 | 0.47 / 0.43 / 0.82 | 0.29 / 0.20 / 0.48 | 0.03 / 0.04 / 0.10 | 0.02 / 0.01 / 0.06 | 19/19/18/19 | 1.00 / 0.10 |
| chair_fatleg | prior_fill | 16/20 | 0.65 / 0.68 / 0.76 | 0.52 / 0.59 / 0.63 | 0.19 / 0.35 / 0.10 | 0.16 / 0.19 / 0.01 | 16/16/15/16 | 0.22 / 1.00 |
| chair_cylleg | evidence_kept | 10/19 | 0.53 / 0.58 / 0.85 | 0.25 / 0.24 / 0.40 | 0.12 / 0.20 / -0.02 | 0.11 / 0.08 / 0.13 | 10/10/8/10 | 1.00 / 0.51 |
| chair_cylleg | prior_fill | 9/17 | 0.42 / 0.64 / 0.98 | 0.40 / 0.58 / 0.53 | 0.35 / 0.76 / 0.16 | 0.24 / 0.18 / 0.01 | 9/9/7/9 | 0.52 / 1.00 |
| chair_backtilt | evidence_kept | 20/20 | 0.50 / 0.88 / 0.87 | 0.20 / 0.55 / 0.62 | 0.07 / 0.03 / -0.01 | 0.02 / 0.02 / 0.02 | 20/18/3/20 | 1.00 / 0.03 |
| chair_backtilt | prior_fill | 20/20 | 0.90 / 0.97 / 0.99 | 0.88 / 0.86 / 0.92 | 0.93 / 0.82 / 0.94 | 0.33 / 0.14 / 0.06 | 20/18/3/20 | 0.03 / 1.00 |
| chair_tallback | evidence_kept | 20/20 | 0.55 / 0.87 / 0.85 | 0.16 / 0.52 / 0.51 |  -  /  -  /  -  | -0.01 / 0.03 / 0.00 | 20/6/0/20 | 1.00 / 0.05 |
| chair_tallback | prior_fill | 14/19 | 0.89 / 0.82 / 0.94 | 0.74 / 0.73 / 0.58 |  -  /  -  /  -  | 0.37 / 0.18 / 0.04 | 14/3/0/14 | 0.31 / 1.00 |
| shortleg | evidence_kept | 22/38 | 0.46 / 0.22 / 0.63 | 0.48 / 0.20 / 0.48 | 0.30 / 0.17 / 0.14 | 0.07 / -0.01 / -0.09 | 22/22/22/22 | 1.00 / 0.56 |
| shortleg | prior_fill | 40/40 | 0.99 / 0.64 / 0.73 | 0.79 / 0.78 / 0.65 | 0.73 / 0.52 / 0.24 | 0.22 / 0.23 / 0.02 | 40/40/40/40 | 0.13 / 1.00 |
| shortleg_b | prior_fill | 36/40 | 1.05 / 0.61 / 0.81 | 0.84 / 0.50 / 0.64 | 0.42 / 0.35 / 0.20 | 0.23 / 0.08 / 0.03 | 36/36/36/36 | 0.22 / 1.00 |
| onearm | prior_fill | 15/15 | 1.03 / 0.96 / 0.97 | 0.90 / 0.84 / 0.69 | 0.79 / 0.76 / 0.62 | 0.48 / 0.28 / 0.22 | 15/15/12/15 | 0.06 / 1.00 |
| onearm_b | prior_fill | 15/15 | 1.01 / 0.96 / 0.99 | 1.00 / 0.96 / 0.96 | 0.81 / 0.52 / 0.41 | 0.37 / 0.24 / 0.15 | 15/15/13/15 | 0.03 / 1.00 |
| table_5leg | evidence_kept | 20/20 | 0.55 / 0.69 / 0.90 | 0.38 / 0.41 / 0.79 | -0.00 / 0.02 / 0.00 | -0.01 / -0.01 / 0.01 | 20/20/20/20 | 1.00 / 0.02 |
| table_3leg | prior_fill | 19/20 | 0.96 / 0.94 / 0.98 | 0.91 / 0.80 / 0.67 | 0.63 / 0.35 / 0.24 | 0.36 / 0.25 / 0.06 | 18/19/13/18 | 0.06 / 1.00 |
| table_shortleg | evidence_kept | 5/9 | -0.39 / 0.14 / 0.40 | -0.10 / 0.01 / 0.44 | -0.05 / 0.14 / -0.06 | 0.04 / 0.16 / -0.07 | 5/5/5/5 | 1.00 / 0.57 |
| table_shortleg | prior_fill | 12/12 | 0.96 / 0.88 / 0.81 | 0.90 / 0.72 / 0.60 | 0.85 / 0.48 / 0.11 | 0.37 / 0.26 / 0.03 | 12/12/12/12 | 0.09 / 1.00 |
| mug_2handle | evidence_kept | 20/20 | 0.08 / 0.26 / 0.19 | 0.04 / 0.62 / 0.79 | -0.00 / 0.20 / 0.08 | -0.01 / 0.03 / 0.01 | 20/20/20/20 | 1.00 / 0.05 |
| mug_nohandle | prior_fill | 20/20 | 1.00 / 0.93 / 1.00 | 1.00 / 0.93 / 0.99 | 1.01 / 0.94 / 1.00 | 0.81 / 0.28 / 0.18 | 19/19/20/19 | 0.04 / 1.00 |
| lamp_2shade | evidence_kept | 20/20 | 0.58 / 0.62 / 0.94 | 0.71 / 0.43 / 0.74 |  -  /  -  /  -  | 0.05 / 0.01 / 0.01 | 20/6/0/20 | 1.00 / 0.01 |
| lamp_flipshade | evidence_kept | 19/20 | 0.43 / 0.73 / 0.88 | -0.14 / -0.04 / 0.09 |  -  /  -  /  -  | 0.03 / 0.03 / 0.02 | 19/1/0/19 | 1.00 / 0.05 |
| lamp_flipshade | prior_fill | 19/20 | 0.93 / 0.96 / 0.98 | 1.55 / 1.47 / 1.29 |  -  /  -  /  -  | 0.26 / 0.32 / 0.09 | 19/1/0/19 | 0.10 / 1.00 |
| faucet_2spout | evidence_kept | 20/20 | 0.23 / 0.34 / 0.68 | 0.16 / 0.35 / 0.51 | 0.13 / 0.22 / 0.24 | 0.04 / 0.06 / 0.01 | 20/20/10/20 | 1.00 / 0.01 |
| faucet_spoutup | evidence_kept | 20/20 | 0.41 / 0.50 / 0.65 | 0.30 / 0.31 / 0.48 | 0.07 / 0.17 / 0.09 | 0.03 / 0.10 / 0.02 | 19/17/3/19 | 1.00 / 0.06 |
| faucet_spoutup | prior_fill | 20/20 | 0.95 / 0.91 / 0.93 | 0.95 / 0.91 / 0.98 | 0.92 / 0.95 / 0.85 | 0.51 / 0.46 / 0.14 | 19/17/3/19 | 0.02 / 1.00 |
| bottle_neckoff | evidence_kept | 20/20 | 0.52 / 0.72 / 0.94 | 0.25 / 0.11 / 0.21 | -0.01 / 0.01 / 0.00 | 0.01 / 0.00 / 0.02 | 19/15/1/19 | 1.00 / 0.06 |
| bottle_neckoff | prior_fill | 19/19 | 0.96 / 0.91 / 0.88 | 0.66 / 0.30 / 0.25 |  -  /  -  /  -  | 0.12 / 0.00 / 0.00 | 18/14/0/18 | 0.08 / 1.00 |
| bottle_2neck | evidence_kept | 20/20 | 0.36 / 0.70 / 0.93 | 0.41 / 0.32 / 0.35 | 0.09 / 0.10 / 0.02 | 0.00 / 0.02 / 0.01 | 20/20/20/20 | 1.00 / 0.03 |
| scissors_3blade | evidence_kept | 19/20 | 0.42 / 0.54 / 0.68 | 0.49 / 0.67 / 0.53 |  -  /  -  /  -  | 0.11 / 0.18 / 0.08 | 18/19/0/18 | 1.00 / 0.14 |
| scissors_longblade | evidence_kept | 20/20 | 0.29 / 0.65 / 0.54 | 0.22 / 0.55 / 0.24 | -0.03 / 1.00 / -0.03 | -0.03 / 0.32 / -0.04 | 20/20/1/20 | 1.00 / 0.12 |
| scissors_longblade | prior_fill | 9/13 | 0.71 / 0.87 / 0.50 | 0.85 / 0.71 / 0.67 |  -  /  -  /  -  | 0.66 / 0.67 / 0.18 | 9/9/0/9 | 0.41 / 1.00 |
| eyeglasses_3lens | evidence_kept | 20/20 | 0.55 / 0.88 / 0.99 | 0.29 / 0.52 / -0.00 |  -  /  -  /  -  | 0.02 / 0.01 / 0.00 | 20/1/0/20 | 1.00 / 0.00 |
| eyeglasses_3lens | prior_fill | 20/20 | 0.96 / 0.99 / 1.00 | 0.98 / 1.01 / 0.20 |  -  /  -  /  -  | 0.32 / 0.10 / 0.07 | 20/1/0/20 | 0.01 / 1.00 |
| eyeglasses_1lens | prior_fill | 20/20 | 0.90 / 0.90 / 0.91 | 0.84 / 0.88 / 0.78 | 0.75 / 0.91 / 0.57 | 0.26 / 0.19 / 0.07 | 20/20/2/20 | 0.01 / 1.00 |
| cultural | evidence_kept | 7/8 | 0.73 / 0.73 / 0.85 | 0.45 / 0.40 / 0.57 | 0.27 / 0.55 / 0.42 | 0.02 / 0.06 / 0.02 | 6/7/3/6 | 1.00 / 0.13 |
| cultural | prior_fill | 8/9 | 0.99 / 0.99 / 1.00 | 0.91 / 0.92 / 0.96 | 0.82 / 0.83 / 0.88 | 0.41 / 0.36 / 0.25 | 7/8/3/7 | 0.13 / 1.00 |
| repair | evidence_kept | 14/19 | 0.10 / 0.34 / 0.71 | 0.21 / 0.44 / 0.42 |  -  /  -  /  -  | -0.02 / 0.14 / 0.04 | 7/14/0/7 | 1.00 / 0.32 |
| repair | prior_fill | 20/20 | 0.62 / 0.69 / 0.99 | 0.76 / 0.75 / 0.78 |  -  /  -  /  -  | 0.37 / 0.41 / 0.27 | 8/20/0/8 | 0.07 / 1.00 |
| repair_b | evidence_kept | 19/22 | 0.17 / 0.30 / 0.46 | 0.25 / 0.44 / 0.28 | 0.31 / 0.50 / 0.08 | 0.13 / 0.13 / 0.13 | 6/19/1/6 | 1.00 / 0.24 |
| repair_b | prior_fill | 22/22 | 0.75 / 0.61 / 0.87 | 0.66 / 0.72 / 0.48 | 0.24 / 0.50 / 0.08 | 0.61 / 0.43 / 0.49 | 6/22/1/6 | 0.08 / 1.00 |

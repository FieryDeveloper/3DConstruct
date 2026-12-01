# Headline: calibrated region score (v2), 29 Nov 2026

Made by `scripts/region2_headline.py` from `data/outputs/region2sil_rows_<tag>.json` (job 5416299). Scale: **1 = the output built what the image shows, 0 = it built the typical version**, calibrated per object with perfect copies of both versions (objects whose copies differ by < 0.5 are dropped). 2% distance threshold. Mean over objects (seeds averaged) with 95% bootstrap CI. n = objects in the V cell. B = Metric B (2D silhouettes from 8 directions) at V, a cross-check (r = 0.95 with v2 over 204 cells). Removed-part rows keep only outputs aligned to within 3% of object size (the removal score alone accepts junk; `results/region2/probe_table.md`). * = thin parts near the threshold, rough.

## Part added or changed: how much of it the model built

| Set | Model | n | V | P | O | C | B at V |
|---|---|---|---|---|---|---|---|
| Chair, 5th leg (procedural) | TripoSR | 20 | 0.89 [0.77, 0.97] | 0.76 | 0.07 | 0.02 | 0.89 |
| Chair, 5th leg (procedural) | TRELLIS | 20 | 0.80 [0.68, 0.91] | 0.75 | 0.06 | 0.01 | 0.87 |
| Chair, 5th leg (procedural) | Hunyuan3D-2mini | 20 | 0.91 [0.88, 0.95] | 0.86 | 0.01 | 0.01 | 0.92 |
| Chair, 5th leg (PartNet) | TripoSR | 19 | 0.73 [0.60, 0.85] | 0.53 | 0.06 | 0.01 | 0.86 |
| Chair, 5th leg (PartNet) | TRELLIS | 19 | 0.80 [0.72, 0.87] | 0.57 | 0.04 | 0.01 | 0.90 |
| Chair, 5th leg (PartNet) | Hunyuan3D-2mini | 19 | 0.91 [0.84, 0.96] | 0.86 | 0.11 | 0.01 | 0.93 |
| Chair, 5th leg (PartNet, batch B) | TripoSR | 30 | 0.76 [0.66, 0.85] | 0.53 | 0.04 | 0.01 | 0.83 |
| Chair, 5th leg (PartNet, batch B) | TRELLIS | 30 | 0.63 [0.52, 0.73] | 0.40 | 0.04 | -0.00 | 0.80 |
| Chair, 5th leg (PartNet, batch B) | Hunyuan3D-2mini | 30 | 0.86 [0.78, 0.93] | 0.72 | 0.04 | 0.01 | 0.89 |
| Table, 5th leg | TripoSR | 20 | 0.55 [0.39, 0.71] | 0.38 | -0.00 | -0.01 | 0.66 |
| Table, 5th leg | TRELLIS | 20 | 0.69 [0.58, 0.79] | 0.41 | 0.02 | -0.01 | 0.76 |
| Table, 5th leg | Hunyuan3D-2mini | 20 | 0.90 [0.85, 0.95] | 0.79 | 0.00 | 0.01 | 0.93 |
| Bottle, 2nd neck | TripoSR | 20 | 0.36 [0.26, 0.45] | 0.41 | 0.09 | 0.00 | 0.62 |
| Bottle, 2nd neck | TRELLIS | 20 | 0.70 [0.54, 0.83] | 0.32 | 0.10 | 0.02 | 0.84 |
| Bottle, 2nd neck | Hunyuan3D-2mini | 20 | 0.93 [0.89, 0.96] | 0.35 | 0.02 | 0.01 | 0.96 |
| Bottle, neck off-centre | TripoSR | 19 | 0.52 [0.39, 0.64] | 0.25 | - | 0.01 | 0.79 |
| Bottle, neck off-centre | TRELLIS | 19 | 0.72 [0.60, 0.83] | 0.11 | - | 0.00 | 0.80 |
| Bottle, neck off-centre | Hunyuan3D-2mini | 19 | 0.94 [0.89, 0.98] | 0.21 | - | 0.02 | 0.90 |
| Lamp, 2nd shade | TripoSR | 20 | 0.58 [0.44, 0.71] | 0.71 | - | 0.05 | 0.94 |
| Lamp, 2nd shade | TRELLIS | 20 | 0.62 [0.48, 0.74] | 0.43 | - | 0.01 | 0.69 |
| Lamp, 2nd shade | Hunyuan3D-2mini | 20 | 0.94 [0.90, 0.98] | 0.74 | - | 0.01 | 0.99 |
| Lamp, shade flipped | TripoSR | 19 | 0.43 [0.30, 0.56] | - | - | 0.03 | 0.73 |
| Lamp, shade flipped | TRELLIS | 19 | 0.73 [0.59, 0.86] | - | - | 0.03 | 0.83 |
| Lamp, shade flipped | Hunyuan3D-2mini | 19 | 0.88 [0.78, 0.96] | - | - | 0.02 | 0.93 |
| Faucet, 2nd spout | TripoSR | 20 | 0.23 [0.12, 0.34] | 0.16 | 0.13 | 0.04 | 0.38 |
| Faucet, 2nd spout | TRELLIS | 20 | 0.34 [0.26, 0.41] | 0.35 | 0.22 | 0.06 | 0.54 |
| Faucet, 2nd spout | Hunyuan3D-2mini | 20 | 0.68 [0.58, 0.77] | 0.51 | 0.24 | 0.01 | 0.87 |
| Faucet, spout turned up | TripoSR | 19 | 0.41 [0.30, 0.53] | 0.30 | - | 0.03 | 0.81 |
| Faucet, spout turned up | TRELLIS | 19 | 0.50 [0.39, 0.62] | 0.31 | - | 0.10 | 0.76 |
| Faucet, spout turned up | Hunyuan3D-2mini | 19 | 0.65 [0.52, 0.77] | 0.48 | - | 0.02 | 0.87 |
| Glasses, 3rd lens | TripoSR | 20 | 0.55 [0.48, 0.61] | - | - | 0.02 | 0.90 |
| Glasses, 3rd lens | TRELLIS | 20 | 0.88 [0.82, 0.92] | - | - | 0.01 | 0.88 |
| Glasses, 3rd lens | Hunyuan3D-2mini | 20 | 0.99 [0.98, 0.99] | - | - | 0.00 | 0.97 |
| Chair, one leg thick | TripoSR | 19 | 0.47 [0.36, 0.57] | 0.29 | 0.03 | 0.02 | 0.65 |
| Chair, one leg thick | TRELLIS | 19 | 0.43 [0.27, 0.57] | 0.20 | 0.04 | 0.01 | 0.66 |
| Chair, one leg thick | Hunyuan3D-2mini | 19 | 0.82 [0.74, 0.90] | 0.48 | 0.10 | 0.06 | 0.85 |
| Chair, back tilted | TripoSR | 20 | 0.50 [0.34, 0.64] | 0.20 | - | 0.02 | 0.73 |
| Chair, back tilted | TRELLIS | 20 | 0.88 [0.77, 0.95] | 0.55 | - | 0.02 | 0.91 |
| Chair, back tilted | Hunyuan3D-2mini | 20 | 0.87 [0.81, 0.93] | 0.62 | - | 0.02 | 0.93 |
| Chair, tall back | TripoSR | 20 | 0.55 [0.41, 0.68] | 0.16 | - | -0.01 | 0.74 |
| Chair, tall back | TRELLIS | 20 | 0.87 [0.81, 0.93] | 0.52 | - | 0.03 | 0.92 |
| Chair, tall back | Hunyuan3D-2mini | 20 | 0.85 [0.71, 0.95] | 0.51 | - | 0.00 | 0.91 |
| Scissors, 3rd blade* | TripoSR | 18 | 0.42 [0.24, 0.59] | 0.49 | - | 0.11 | 0.47 |
| Scissors, 3rd blade* | TRELLIS | 18 | 0.54 [0.40, 0.68] | 0.67 | - | 0.18 | 0.56 |
| Scissors, 3rd blade* | Hunyuan3D-2mini | 18 | 0.68 [0.55, 0.79] | 0.53 | - | 0.08 | 0.64 |
| Scissors, long blade* | TripoSR | 20 | 0.29 [0.11, 0.47] | 0.22 | - | -0.03 | 0.36 |
| Scissors, long blade* | TRELLIS | 20 | 0.65 [0.53, 0.76] | 0.55 | - | 0.32 | 0.61 |
| Scissors, long blade* | Hunyuan3D-2mini | 20 | 0.54 [0.38, 0.69] | 0.24 | - | -0.04 | 0.50 |
| Mug, 2nd handle (V view broken: read P) | TripoSR | 20 | 0.08 [0.02, 0.15] | 0.04 | -0.00 | -0.01 | 0.18 |
| Mug, 2nd handle (V view broken: read P) | TRELLIS | 20 | 0.26 [0.17, 0.36] | 0.62 | 0.20 | 0.03 | 0.43 |
| Mug, 2nd handle (V view broken: read P) | Hunyuan3D-2mini | 20 | 0.19 [0.07, 0.35] | 0.79 | 0.08 | 0.01 | 0.25 |

## Part removed or shortened: how far the model left it out (1 = left out, as in the image)

| Set | Model | n | V | P | O | C | B at V |
|---|---|---|---|---|---|---|---|
| Chair, leg removed | TripoSR | 18 | 0.98 [0.95, 1.01] | 0.92 | 0.57 | 0.13 | 0.94 |
| Chair, leg removed | TRELLIS | 18 | 0.99 [0.98, 1.00] | 0.93 | 0.26 | 0.15 | 0.96 |
| Chair, leg removed | Hunyuan3D-2mini | 20 | 1.00 [0.99, 1.01] | 0.82 | 0.21 | 0.09 | 0.97 |
| Table, leg removed | TripoSR | 15 | 1.00 [0.95, 1.03] | 0.89 | 0.58 | 0.31 | 0.92 |
| Table, leg removed | TRELLIS | 16 | 0.93 [0.86, 0.99] | 0.78 | 0.31 | 0.24 | 0.92 |
| Table, leg removed | Hunyuan3D-2mini | 17 | 0.98 [0.96, 0.99] | 0.66 | 0.24 | 0.03 | 0.96 |
| Armchair, arm removed | TripoSR | 13 | 1.03 [1.00, 1.08] | 0.87 | 0.83 | 0.35 | 0.95 |
| Armchair, arm removed | TRELLIS | 15 | 0.96 [0.92, 1.02] | 0.79 | 0.65 | 0.27 | 0.87 |
| Armchair, arm removed | Hunyuan3D-2mini | 15 | 0.97 [0.95, 0.99] | 0.67 | 0.58 | 0.22 | 0.90 |
| Armchair, arm removed (batch B) | TripoSR | 15 | 1.01 [0.99, 1.02] | 1.00 | 0.81 | 0.32 | 0.97 |
| Armchair, arm removed (batch B) | TRELLIS | 14 | 0.96 [0.91, 0.99] | 0.96 | 0.44 | 0.15 | 0.92 |
| Armchair, arm removed (batch B) | Hunyuan3D-2mini | 15 | 0.99 [0.98, 1.00] | 0.96 | 0.41 | 0.15 | 0.96 |
| Glasses, lens removed | TripoSR | 18 | 0.95 [0.90, 0.99] | 0.92 | - | 0.26 | 0.88 |
| Glasses, lens removed | TRELLIS | 16 | 0.91 [0.82, 0.98] | 0.88 | - | 0.07 | 0.85 |
| Glasses, lens removed | Hunyuan3D-2mini | 19 | 0.91 [0.83, 0.97] | 0.74 | - | 0.05 | 0.85 |
| Mug, handle removed | TripoSR | 17 | 1.00 [0.99, 1.01] | 1.00 | 1.01 | 0.76 | 0.97 |
| Mug, handle removed | TRELLIS | 19 | 0.96 [0.92, 0.99] | 0.93 | 0.94 | 0.27 | 0.94 |
| Mug, handle removed | Hunyuan3D-2mini | 19 | 1.00 [0.99, 1.00] | 0.99 | 1.00 | 0.18 | 0.98 |
| Chair, leg shortened | TripoSR | 40 | 0.99 [0.92, 1.06] | 0.79 | 0.73 | 0.22 | 0.76 |
| Chair, leg shortened | TRELLIS | 40 | 0.61 [0.50, 0.71] | 0.67 | 0.27 | 0.13 | 0.61 |
| Chair, leg shortened | Hunyuan3D-2mini | 40 | 0.73 [0.63, 0.83] | 0.65 | 0.24 | 0.02 | 0.77 |
| Chair, leg shortened (batch B) | TripoSR | 36 | 1.05 [0.96, 1.12] | 0.84 | 0.42 | 0.23 | 0.82 |
| Chair, leg shortened (batch B) | TRELLIS | 36 | 0.61 [0.49, 0.72] | 0.48 | 0.27 | 0.08 | 0.71 |
| Chair, leg shortened (batch B) | Hunyuan3D-2mini | 36 | 0.81 [0.71, 0.90] | 0.64 | 0.20 | 0.03 | 0.83 |
| Table, leg shortened | TripoSR | 9 | 0.94 [0.70, 1.11] | 0.88 | 0.75 | 0.24 | 0.70 |
| Table, leg shortened | TRELLIS | 12 | 0.88 [0.78, 0.98] | 0.68 | 0.46 | 0.26 | 0.68 |
| Table, leg shortened | Hunyuan3D-2mini | 12 | 0.80 [0.71, 0.89] | 0.60 | 0.11 | 0.03 | 0.79 |
## Shortened leg by amount (v2, alignment-gated; V / O / C; batch A, batch B; ~10 and ~9 objects per cell)

| Shortened by | TripoSR V | TRELLIS V | Hunyuan V | Hunyuan O | Hunyuan C |
|---|---|---|---|---|---|
| 10 % | 0.98, 0.97 | 0.46, 0.22 | 0.41, 0.55 | 0.32, 0.31 | 0.04, 0.06 |
| 20 % | 1.00, 1.10 | 0.49, 0.48 | 0.78, 0.78 | 0.22, 0.13 | 0.02, 0.03 |
| 35 % | 1.00, 1.07 | 0.66, 0.82 | 0.87, 0.93 | 0.26, 0.19 | 0.00, 0.02 |
| 50 % | 0.97, 1.05 | 0.83, 0.91 | 0.86, 0.97 | 0.18, 0.16 | 0.02, 0.01 |

Small shortenings are partly restored in plain view (TRELLIS and Hunyuan); large ones are kept. TripoSR scores ~1 at every amount but also leaves leg ends off the typical chair (C 0.13-0.38), so its score here says little.

## Earlier claims (whole-object PDR and old region metrics, RESULTS.md 3.x / README) checked against v2

| Earlier claim | v2 | Verdict |
|---|---|---|
| 5th table leg kept 89 % when visible (Hunyuan) | 0.90 | holds |
| 2nd bottle neck kept 93 % visible, 8 % hidden (Hunyuan) | 0.93 / 0.02 | holds |
| Thick leg: TRELLIS keeps only half | 0.43 | holds |
| Leg shortened 20 %: half restored | TRELLIS 0.49 (holds); Hunyuan 0.78, i.e. ~22 % restored | holds for TRELLIS only |
| Visibly missing armrest: 11 % put back | 1 - (0.96 to 1.03): 0 to 4 % | smaller than stated |
| Visibly missing table leg 38 % repaired | 1 - (0.93 to 1.00): 0 to 7 % | **does not hold** |
| Table leg shortened to 65 %: 52 % restored in plain view | 1 - (0.80 to 0.94): 6 to 20 % | **does not hold** (n = 9 to 12) |
| Missing lens 29 % rebuilt in plain view | 1 - (0.91 to 0.95): 5 to 9 % | **does not hold** |
| Mug 2nd handle 91 % kept at P (Hunyuan) | 0.79 | smaller than stated |
| Damage: 40-54 % of a visible bite filled back | not measurable (8 or fewer objects pass the copy check at V) | open |

## Threshold sensitivity (v2, ungated, from region2sil summaries; each cell = tau 1 % / 2 % / 3 % of object size)

Absolute values move with the threshold (Hunyuan, procedural 5th leg at V: 0.65 / 0.91 / 0.99), but at every threshold V is far above O and C for added parts, removed parts stay left out at V (0.93 to 1.01), and the ordering of models is unchanged. Examples, Hunyuan V / O / C:
- PartNet 5th leg: 0.69/0.91/0.97, 0.06/0.11/0.13, 0.00/0.01/0.00
- Table 5th leg: 0.69/0.90/0.97, 0.00/0.00/0.00, 0.00/0.01/0.01
- Faucet 2nd spout: 0.45/0.68/0.77, 0.15/0.24/0.28, 0.01/0.01/0.01
- Chair leg shortened: 0.83/0.73/0.76, 0.47/0.24/0.13, 0.25/0.02/0.00
Quote absolute numbers at 2 % only; quote comparisons (V vs O vs C, model vs model) freely.

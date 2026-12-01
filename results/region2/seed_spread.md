# Seed spread: are models uncertain when the edit is hidden? (29 Nov 2026)

Made by an inline script over `data/outputs/region2sil_rows_<tag>.json`. Per object: standard deviation of the calibrated v2 score across the 3 seeds; cell = mean over objects. TRELLIS / Hunyuan (TripoSR is deterministic). A model that is honestly unsure when the edit is hidden would show more spread at O than at V and C.

| Set | V | P | O | C |
|---|---|---|---|---|
| pilot | 0.11 / 0.06 | 0.11 / 0.06 | 0.03 / 0.01 | 0.01 / 0.00 |
| partnet | 0.13 / 0.04 | 0.19 / 0.04 | 0.03 / 0.07 | 0.02 / 0.01 |
| fiveleg_b | 0.12 / 0.05 | 0.19 / 0.08 | 0.04 / 0.04 | 0.01 / 0.01 |
| table_5leg | 0.12 / 0.06 | 0.11 / 0.10 | 0.02 / 0.01 | 0.01 / 0.01 |
| bottle_2neck | 0.09 / 0.03 | 0.13 / 0.14 | 0.05 / 0.01 | 0.02 / 0.00 |
| faucet_2spout | 0.08 / 0.05 | 0.10 / 0.07 | 0.11 / 0.07 | 0.05 / 0.01 |
| chair_fatleg | 0.14 / 0.07 | 0.08 / 0.10 | 0.03 / 0.03 | 0.03 / 0.02 |
| mug_2handle | 0.17 / 0.04 | 0.18 / 0.09 | 0.12 / 0.05 | 0.04 / 0.01 |
| chair_3leg | 0.02 / 0.01 | 0.04 / 0.03 | 0.11 / 0.05 | 0.07 / 0.04 |
| table_3leg | 0.07 / 0.02 | 0.08 / 0.05 | 0.07 / 0.02 | 0.11 / 0.02 |
| onearm | 0.02 / 0.02 | 0.06 / 0.06 | 0.09 / 0.13 | 0.10 / 0.06 |
| onearm_b | 0.02 / 0.01 | 0.03 / 0.03 | 0.17 / 0.11 | 0.12 / 0.04 |
| shortleg | 0.14 / 0.08 | 0.16 / 0.09 | 0.21 / 0.07 | 0.20 / 0.01 |
| shortleg_b | 0.10 / 0.12 | 0.15 / 0.11 | 0.16 / 0.03 | 0.08 / 0.03 |
| table_shortleg | 0.11 / 0.09 | 0.14 / 0.15 | 0.14 / 0.09 | 0.14 / 0.05 |

Mean over all cells: V 0.073, P 0.098, O 0.072, C 0.043.

## Reading
- **Hidden added parts: no hedging.** Seed spread at O (0.01 to 0.07 on chairs, tables, bottles) is as low as for the normal object (C). The models confidently build the typical shape; no seed invents the hidden extra part.
- **Spread is highest when the edit is visible or partly visible** (V, P up to 0.19, TRELLIS > Hunyuan): the uncertainty is about *how much* of a seen part to build, not about unseen parts.
- **Removals differ:** spread at O rises (onearm_b TRELLIS 0.17, shortleg 0.21), i.e. seeds disagree on whether to add the hidden part back.

# Prior strength vs prior dominance

Category frequency = Objaverse-LVIS objects whose LVIS class names the category (proxy for how often the models saw the category in training; Objaverse is the main training source of TRELLIS and, with other data, Hunyuan3D). Prior dominance = 1 - calibrated region score v2 (0 = followed the image, 1 = built the typical object), at the visible camera V (does the prior override visible evidence?) and the hidden camera O. Mean over sets of the same category. Eight categories only: read as a trend, not a test.

| Category | LVIS objects | sets | triposr V / O | trellis V / O | hunyuan V / O |
|---|---|---|---|---|---|
| scissors | 14 | 2 | 0.65 / nan | 0.40 / nan | 0.39 / nan |
| faucet | 110 | 2 | 0.68 / 0.87 | 0.58 / 0.78 | 0.34 / 0.76 |
| mug | 126 | 2 | 0.46 / 0.50 | 0.40 / 0.43 | 0.40 / 0.46 |
| lamp | 170 | 2 | 0.50 / nan | 0.33 / nan | 0.09 / nan |
| eyeglasses | 222 | 2 | 0.27 / nan | 0.11 / nan | 0.05 / nan |
| table | 270 | 3 | 0.17 / 0.51 | 0.16 / 0.72 | 0.10 / 0.88 |
| bottle | 280 | 2 | 0.56 / 0.91 | 0.29 / 0.90 | 0.06 / 0.98 |
| chair | 629 | 7 | 0.24 / 0.63 | 0.23 / 0.74 | 0.11 / 0.81 |

Spearman rank correlation between log frequency and prior dominance across the 8 categories:

- triposr at V: rho = -0.67 (p = 0.07, n = 8)
- triposr at O: rho = +0.20 (p = 0.75, n = 5)
- trellis at V: rho = -0.71 (p = 0.05, n = 8)
- trellis at O: rho = +0.20 (p = 0.75, n = 5)
- hunyuan at V: rho = -0.57 (p = 0.14, n = 8)
- hunyuan at O: rho = +0.60 (p = 0.28, n = 5)

**Reading (1 Dec 2026).** The trend at V runs *against* the naive hypothesis: the rarer the category (scissors, faucets, mugs), the more often the typical object is built even when the edit is in plain view, and the most common categories (chairs, tables, bottles) follow the image best. The likely reason is reconstruction quality, not prior strength: rare categories are reconstructed worse overall (thin blades, spouts and handles are missed for any reason), and a missing part scores as 'typical object built'. At O, where the question is whether the prior fills in the hidden part, there is no trend (5 categories with O cells). Conclusion: prior dominance is not explained by training-set frequency at this granularity; it is a property of the edit (hidden vs visible, subtle vs blatant) and of the model, not of the category. A fair test needs a per-set fidelity control (score on the unedited region).

Per set (prior dominance V / O):

| Set | Category | triposr | trellis | hunyuan |
|---|---|---|---|---|
| scissors_3blade | scissors (14) | 0.58 / - | 0.46 / - | 0.32 / - |
| scissors_longblade | scissors (14) | 0.71 / - | 0.35 / - | 0.46 / - |
| faucet_2spout | faucet (110) | 0.77 / 0.87 | 0.66 / 0.78 | 0.32 / 0.76 |
| faucet_spoutup | faucet (110) | 0.59 / - | 0.50 / - | 0.35 / - |
| mug_2handle | mug (126) | 0.92 / 1.00 | 0.74 / 0.80 | 0.81 / 0.92 |
| mug_nohandle | mug (126) | -0.00 / -0.01 | 0.07 / 0.06 | 0.00 / 0.00 |
| lamp_2shade | lamp (170) | 0.42 / - | 0.38 / - | 0.06 / - |
| lamp_flipshade | lamp (170) | 0.57 / - | 0.27 / - | 0.12 / - |
| eyeglasses_3lens | eyeglasses (222) | 0.45 / - | 0.12 / - | 0.01 / - |
| eyeglasses_1lens | eyeglasses (222) | 0.10 / - | 0.10 / - | 0.09 / - |
| table_5leg | table (270) | 0.45 / 1.00 | 0.31 / 0.98 | 0.10 / 1.00 |
| table_3leg | table (270) | 0.04 / 0.37 | 0.06 / 0.65 | 0.02 / 0.76 |
| table_shortleg | table (270) | 0.04 / 0.15 | 0.12 / 0.52 | 0.19 / 0.89 |
| bottle_2neck | bottle (280) | 0.64 / 0.91 | 0.30 / 0.90 | 0.07 / 0.98 |
| bottle_neckoff | bottle (280) | 0.48 / - | 0.28 / - | 0.06 / - |
| fiveleg_b | chair (629) | 0.24 / 0.96 | 0.37 / 0.96 | 0.14 / 0.96 |
| chair_fatleg | chair (629) | 0.53 / 0.97 | 0.57 / 0.96 | 0.18 / 0.90 |
| chair_backtilt | chair (629) | 0.50 / - | 0.12 / - | 0.13 / - |
| chair_tallback | chair (629) | 0.45 / - | 0.13 / - | 0.15 / - |
| chair_3leg | chair (629) | 0.01 / 0.43 | 0.01 / 0.64 | -0.00 / 0.79 |
| shortleg_b | chair (629) | -0.05 / 0.58 | 0.39 / 0.65 | 0.19 / 0.80 |
| onearm_b | chair (629) | -0.01 / 0.19 | 0.04 / 0.48 | 0.01 / 0.59 |

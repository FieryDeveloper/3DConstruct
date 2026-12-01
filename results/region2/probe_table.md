# Calibration probes: how the scores treat known-good and known-bad outputs

Scale as for model outputs: 1 = followed the image, 0 = typical version. Every object of all 30 sets. Cell: mean (share of objects on the wrong side of 0.5; n objects). Made by `scripts/probe_table.py`.

| Probe | Should be | v2, added part | v2, removed part | Metric B (2D) |
|---|---|---|---|---|
| edited object, random pose | ~1 | 1.00 (0% wrong; n=428) | 1.00 (1% wrong; n=393) | 0.98 (0% wrong; n=566) |
| edited object + 1% noise | ~1 | 0.99 (0% wrong; n=428) | 0.90 (6% wrong; n=393) | 0.94 (1% wrong; n=566) |
| typical object | low | -0.00 (0% wrong; n=428) | 0.01 (1% wrong; n=393) | 0.02 (0% wrong; n=566) |
| a different object | low | 0.17 (18% wrong; n=428) | 0.92 (92% wrong; n=393) | 0.56 (55% wrong; n=566) |
| sphere | low | 0.00 (2% wrong; n=428) | 0.99 (98% wrong; n=393) | 0.49 (47% wrong; n=566) |
| bounding box | low | 0.11 (9% wrong; n=428) | 0.86 (85% wrong; n=393) | 0.49 (45% wrong; n=566) |

## Sets where a bad probe scores above 0.5 on average

- a different object, v2, added part: eyeglasses_3lens 0.61
- a different object, v2, removed part: bottle_neckoff 0.89, chair_3leg 0.83, chair_backtilt 0.77, chair_cylleg 0.90, chair_fatleg 0.89, chair_tallback 0.84, cultural 0.97, eyeglasses_1lens 0.99, eyeglasses_3lens 0.90, faucet_spoutup 0.88, lamp_flipshade 0.96, mug_nohandle 0.98, onearm 0.85, onearm_b 0.88, repair 0.93, repair_b 0.69, scissors_longblade 0.53, shortleg 1.09, shortleg_b 1.04, table_3leg 1.00, table_shortleg 1.00
- a different object, Metric B (2D): bottle_neckoff 0.58, chair_3leg 0.69, eyeglasses_1lens 0.95, eyeglasses_3lens 0.71, faucet_spoutup 0.60, lamp_2shade 0.66, mug_nohandle 0.92, onearm 0.68, onearm_b 0.70, repair 0.61, shortleg 0.85, shortleg_b 0.84, table_3leg 0.88, table_shortleg 0.73
- sphere, v2, removed part: bottle_neckoff 1.08, chair_3leg 0.85, chair_backtilt 0.97, chair_cylleg 0.89, chair_fatleg 0.84, chair_tallback 1.20, cultural 0.98, eyeglasses_1lens 0.99, eyeglasses_3lens 0.98, faucet_spoutup 0.97, lamp_flipshade 0.79, mug_nohandle 1.02, onearm 0.89, onearm_b 0.83, repair 0.95, repair_b 0.88, scissors_longblade 1.27, shortleg 1.11, shortleg_b 1.15, table_3leg 0.95, table_shortleg 1.10
- sphere, Metric B (2D): chair_3leg 0.64, chair_backtilt 0.58, chair_cylleg 0.53, eyeglasses_1lens 0.88, faucet_spoutup 0.58, fiveleg_b 0.70, mug_nohandle 0.96, onearm 0.53, partnet 0.61, pilot 0.79, repair 0.63, repair_b 0.66, shortleg 0.62, shortleg_b 0.64, table_3leg 0.62, table_5leg 0.67, table_shortleg 0.78
- bounding box, v2, added part: scissors_3blade 0.72
- bounding box, v2, removed part: bottle_neckoff 0.94, chair_3leg 0.86, chair_backtilt 0.83, chair_cylleg 1.20, chair_fatleg 0.65, chair_tallback 1.17, cultural 0.88, eyeglasses_1lens 0.73, eyeglasses_3lens 0.60, faucet_spoutup 0.92, lamp_flipshade 0.73, mug_nohandle 1.02, onearm 0.76, onearm_b 0.76, repair 0.61, scissors_longblade 0.64, shortleg 1.14, shortleg_b 1.15, table_3leg 0.78, table_shortleg 0.89
- bounding box, Metric B (2D): bottle_2neck 0.50, chair_3leg 0.64, chair_backtilt 0.55, chair_cylleg 0.56, chair_fatleg 0.52, fiveleg_b 0.83, mug_nohandle 0.87, partnet 0.72, pilot 0.85, scissors_3blade 0.82, shortleg 0.82, shortleg_b 0.69, table_3leg 0.50, table_5leg 0.68, table_shortleg 0.60

## Reading
- Good probes (edited object in a random pose, with or without 1% noise) score 0.90 to 1.00 on every score: the alignment and calibration are robust.
- Added-part score (v2) rejects junk: sphere 0.00, box 0.11, a different object 0.17.
- **Removed-part score (v2) accepts junk:** sphere 0.99, box 0.86, a different object 0.92. It only checks that the removed part is absent, and junk has no part there. A removal score is only meaningful for an output that also matches the rest of the object.
- Metric B (2D) puts junk near 0.5 (uninformative rather than wrong); it does not separate junk from a half-built part.

## Real outputs are not junk (checked 29 Nov)
Alignment error (median distance from the shared geometry to the output, fraction of object size), removal sets:
real outputs at V median 0.007-0.013, 95th percentile 0.02-0.06; sphere 0.04-0.29; box 0.04-0.09; edited copy 0.002-0.005.
Dropping outputs with error > 0.03 (3-21% of outputs per set) changes the removed-part V scores by at most 0.05 (e.g. chair_3leg Hunyuan 1.00 -> 1.00, shortleg TRELLIS 0.64 -> 0.61, eyeglasses_1lens TripoSR 0.90 -> 0.95).
Proposal: report removal scores with this gate (align_resid <= 0.03).

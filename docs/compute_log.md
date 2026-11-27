# Compute log

| Date | Milestone | Job | GPUs | Wall-clock | GPU-hours | Notes |
|---|---|---|---|---|---|---|
| 2026-09-28 | M0 | 23586 | 1x RTX 6000 Ada (gpu1) | 49 s | 0.014 | TripoSR on gso_m0_10, all PASS |
| 2026-09-29 | env | 23620 | CPU only (16 cores) | 5 min 29 s | 0 | cs-trellis build |
| 2026-09-29 | M1 | 23621 | 1x RTX 6000 Ada | 12 min 54 s | 0.22 | TripoSR gso_val50 + metrics + align test |
| 2026-09-29 | M2 | 23623 | 1x RTX 6000 Ada | 36 min 52 s | 0.61 | TRELLIS gso_val50 (glb + raw) |
| 2026-09-29 | M3 | 23631 | 1x RTX 6000 Ada | 28 min 39 s | 0.48 | Blender harness 512 px + TRELLIS |
| 2026-09-29 | M3b | 23638 | 1x RTX 6000 Ada | 28 min 30 s | 0.48 | Blender harness 1024 px + TRELLIS |
| 2026-09-29 | M4 | 23634 | 1x RTX 6000 Ada | 3 min 9 s | 0.05 | 20 pilot chairs built + contact sheet |
| 2026-09-29 | M5 | 23639 | 1x RTX 6000 Ada | 2 min 3 s | 0.03 | camera search + V/P/O/C renders |
| 2026-09-29 | M6 | 23641 | 3x RTX 6000 Ada | 1 h 10 min 45 s | 3.54 | TripoSR + TRELLIS generation + eval |
| 2026-09-29 | M6b | 23648 | 1x RTX 6000 Ada | 1 h 24 min 29 s | 1.41 | Hunyuan3D-2mini generation + eval (all 3 models) |
| 2026-09-29 | M4–M6 PartNet | partnet_m4_m6 | 3x RTX 6000 Ada | ~2 h | ~6 | PartNet five-legged chairs, 3 models |
| 2026-11-05 | cultural pilot | cultural_pilot | 1x RTX 6000 Ada | ~25 min | 0.4 | TRELLIS on 9 cultural objects, feature visible |
| 2026-11-11 | re-score | 46592 | CPU (24 cores) | 1 h 38 min | 0 | pilot + PartNet five-leg re-scored with normalized PDR / region metrics / diversity |
| 2026-11-11 | shortleg | 46593 | 2x RTX 6000 Ada | 3 h 38 min | 7.3 | build + cameras + TripoSR/Hunyuan; TRELLIS died (process cap) |
| 2026-11-11 | onearm | 46594 | 2x RTX 6000 Ada | 1 h 19 min | 2.6 | build + cameras + TripoSR/Hunyuan; TRELLIS died (process cap) |
| 2026-11-11 | cultural, repair | 46591, 46595 | 2x RTX 6000 Ada | 1 min, 1 min | 0.1 | failed at generation start (process cap) / 0 watertight GSO meshes |
| 2026-11-12 | diagnostics | 48794, 48799, 48801 | CPU | 3 min | 0 | process-cap diagnosis, LD_PRELOAD shim, repair build test |
| 2026-11-12 | onearm resume | 48796 | 2x RTX 6000 Ada | 1 h 02 min | 2.1 | TRELLIS generation + full re-score |
| 2026-11-12 | shortleg resume | 48797 | 2x RTX 6000 Ada | 2 h 42 min | 5.4 | TRELLIS generation + full re-score |
| 2026-11-12 | cultural V/O | 48800 | 2x RTX 6000 Ada | 45 min | 1.5 | 9 objects × V/P/O/C × 3 models |
| 2026-11-12 | repair | 48802 | 2x RTX 6000 Ada | 1 h 03 min | 2.1 | 20 GSO bites: build + cameras + 3 models + scoring |
| 2026-11-19 | shortleg_b | 52698 | 2x RTX 6000 Ada | 3 h 46 min | 7.5 | 40 chairs × 4 magnitudes, replication batch, 3 models |
| 2026-11-19 | onearm_b | 52700 | 2x RTX 6000 Ada | 1 h 26 min | 2.9 | 15 armchairs, replication batch |
| 2026-11-19 | fiveleg_b | 52702 | 2x RTX 6000 Ada | 2 h 58 min | 5.9 | 30 chairs, replication batch |
| 2026-11-19 | repair_b | 52703 | 2x RTX 6000 Ada | 1 h 00 min | 2.0 | 22 GSO bites, replication batch |
| 2026-11-20 | chair_3leg | 52706 | 2x RTX 6000 Ada | 2 h 02 min | 4.1 | 20 chairs, one leg deleted |
| 2026-11-20 | chair_cylleg | 52710 | 2x RTX 6000 Ada | 1 h 51 min | 3.7 | 20 chairs, one leg → cylinder |
| 2026-11-20 | chair_backtilt | 52911 | 2x RTX 6000 Ada | 1 h 42 min | 3.4 | 20 chairs, back tilted ±30° |
| 2026-11-20 | chair_fatleg | 52912 | 2x RTX 6000 Ada | 2 h 01 min | 4.0 | 20 chairs, one leg 2.6× thick |
| 2026-11-20 | chair_tallback | 52913 | 2x RTX 6000 Ada | 1 h 24 min | 2.8 | 20 chairs, back 1.6× tall |
| 2026-11-20 | PartNet table/mug extraction | 52915 | CPU | 26 s | 0 | 399 objects unzipped by anno id |
| 2026-11-20 | table_5leg | 52916 | 2x RTX 6000 Ada | 1 h 49 min | 3.6 | 20 tables, fifth leg |
| 2026-11-20 | mug_nohandle | 52917 + 53143 | 2x RTX 6000 Ada | 1 h 55 min + 50 min | 5.5 | 20 mugs, handle deleted; first run lost its scoring to the /common quota, resumed |
| 2026-11-20 | table_3leg, mug_2handle, table_shortleg | 52918–52920 | – | 0 | 0 | failed at start: /common quota exceeded |
| 2026-11-21 | table_3leg | 53144 | 2x RTX 6000 Ada | 1 h 42 min | 3.4 | 20 tables, one leg deleted |
| 2026-11-21 | mug_2handle | 53145 | 2x RTX 6000 Ada | 2 h 01 min | 4.0 | 20 mugs, second handle at 180° |
| 2026-11-21 | table_shortleg | 53146 | 2x RTX 6000 Ada | 1 h 06 min | 2.2 | 12 tables, one leg at 65 % |
| 2026-11-25 | sycamore: env build | 5266760 (sycamore, small) | CPU 16 | 29 min | 0 | cs-triposr / cs-hunyuan / cs-trellis built from the install.sh scripts; prebuilt wheels, flash-attn 2.6.3 |
| 2026-11-25 | sycamore: scoring reproduction | 5266974 (sycamore, small) | CPU 24 | 51 min | 0 | `m6_eval.py --tag mug_nohandle` reproduces the 21 Nov summary exactly |
| 2026-11-25 | sycamore: GPU verification | 5266978 (sycamore, h100_priority) | 1x H100 | 50 min | 0.8 | imports OK; mug_nohandle seed 0 regenerated: Chamfer vs published meshes 0.006 (TripoSR) / 0.008 (TRELLIS, Hunyuan), 77 pairs each |
| 2026-11-25 | gpu1: PartNet extraction + copy | 56131, 56134 | CPU | ~2 h | 0 | Scissors/Lamp/Faucet/Bottle meshes (4,894 objects) extracted, data_v0 (67 GB) rsynced to sycamore /work |
| 2026-11-25 | Metric A re-score | 5266392 (array 0-19) | CPU only, 48 cores/task | see sacct | 0 | scripts/score_region.py, all 20 sets, 10,556 meshes, 0 errors |
| 2026-11-25 | sycamore: build + cameras, lamps / faucets / eyeglasses | 5267048 (h100_priority) | 1x H100 | 32 min | 0.5 | `build_cams_multi.sbatch configs/sets/wave3_ready.txt`: lamp_2shade, lamp_flipshade, faucet_2spout, faucet_spoutup (first try), eyeglasses_3lens, eyeglasses_1lens; 20 objects each |
| 2026-11-25 | sycamore: faucet_spoutup rebuilds | 5267284, 5267411 | 1x H100 | 7 + 7 min | 0.2 | pivot/direction fixes for `angle_deg=up`; final list 20 objects, spouts point up |
| 2026-11-25 | sycamore: bottle sets build + cameras | 5267430, 5267450 | 1x H100 | 3 + 5 min | 0.1 | bottle_neckoff (20); bottle_2neck at 1.0 / 1.2 neck widths failed gates, seated copy (z -0.3) gives 20 |
| 2026-11-25 | sycamore: scissors sets build + cameras | 5267476 | 1x H100 | 8 min | 0.1 | scissors_3blade, scissors_longblade (20 each; clearance gate recorded only) |
| 2026-11-26 | lamp_2shade | 5267317 (sycamore) | 2x H100 | 1 h 10 min | 2.3 | 20 lamps, second shade on top; generation 19 min, no O camera |
| 2026-11-26 | lamp_flipshade | 5267318 (sycamore) | 2x H100 | 1 h 14 min | 2.5 | 20 lamps, shade flipped about its top; no O camera |
| 2026-11-26 | faucet_2spout | 5267319 (sycamore) | 2x H100 | 1 h 37 min | 3.2 | 20 faucets, second spout rotated 180 deg about the frame; O for 10 |
| 2026-11-26 | faucet_spoutup | 5267320 (sycamore) | 2x H100 | 1 h 23 min | 2.8 | 20 faucets (19 scored), spout rotated to point up; O for 3, P for 17 |
| 2026-11-26 | eyeglasses_3lens | 5267321 (sycamore) | 2x H100 | 57 min | 1.9 | 20 procedural frames with a third lens; no O camera |
| 2026-11-26 | eyeglasses_1lens | 5267322 (sycamore) | 2x H100 | 1 h 26 min | 2.9 | 20 procedural frames with one lens removed; O for 2 |
| 2026-11-26 | bottle_neckoff | 5267432 (sycamore) | 2x H100 | 1 h 05 min | 2.2 | 20 lidless bottles (19 scored), neck moved 0.8 neck-widths off-centre; P for 15, O for 1 |
| 2026-11-26 | bottle_2neck | 5267578 (sycamore) | 2x H100 | 1 h 26 min | 2.9 | 20 bottles, second neck beside the first; all 20 have V/P/O/C |
| 2026-11-26 | scissors_3blade | 5267581 (sycamore) | 2x H100 | 59 min | 2.0 | 20 scissors (19 scored), third blade fanned 30 deg about the screw; O for 1 |
| 2026-11-26 | scissors_longblade | 5267582 (sycamore) | 2x H100 | 1 h 01 min | 2.0 | 20 scissors, one blade scaled 1.6x from the screw; O for 1 |

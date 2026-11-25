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

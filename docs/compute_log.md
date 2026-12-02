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
| 2026-11-29 | Metric A re-score, wave 3 | 5411422 (array 20-29) | CPU, 48 cores/task | 1-3 min each | 0 | scripts/score_region.py on the ten wave-3 sets, 4,004 meshes, 0 errors |
| 2026-11-29 | Metric A v2 perfect-copy tests | 5411460, 5411468, 5411483, 5411494, 5411553, 5411554, 5411561 | CPU, small | 1-10 min each | 0 | logs/copytest/: v1 fails the copy check (bottle_2neck copy 0.20); alignment fixes tested |
| 2026-11-29 | Metric A v2 intermediate re-scores | 5411501, 5411577, 5411669 | CPU, 48 cores/task | ~15 min | 0 | superseded by 5413748 (alignment target changed each time) |
| 2026-11-29 | Metric A v2 final, all 30 sets | 5413748 (array 0-29) | CPU, 48 cores/task | ~35 min | 0 | 15,806 rows, 0 errors; results/region2/ |
| 2026-11-29 | Removal control: typical object from the O camera, 8 removal/shortening sets (170 objects) | 5416261 | 2x H100 | queued | - | scripts/canon_o_gen.sbatch (render_canon_o.py + m6_generate, tags <set>_co); first CPU attempt 5416253 failed (camera search needs GPU) |
| 2026-11-29 | Metric B (silhouette@2d, 8 views) + v2 re-score, all 30 sets | 5416299 (array 0-29) | CPU, 48 cores/task | queued | 0 | score_region.py --sil -> data/outputs/region2sil_*; test on 40 bottle_2neck meshes: copies 0.97 / 0.03 |
| 2026-11-29 | Calibration probes (6 fake outputs per object: edited copy posed / noisy, typical, other object, sphere, box), all 30 sets | 5416317 (array 0-29, small, 16 CPUs) | CPU | ~10 min | 0 | make_probes.py + score_region.py --sil; table results/region2/probe_table.md; 0 errors |
| 2026-11-29 | Removal control re-submitted: render on CPU from saved cameras.json (5424145, array 0-7, small), then generation (5424146, 2x H100, afterok) | 5424145, 5424146 | CPU + 2x H100 | queued | - | 5416261 failed: search_object writes cameras.json into guam's built dir (no write access); now read the saved camera |
| 2026-11-29 | Removal control scoring (afterok 5424146): score_region.py --tag <set>_co --sil, 8 sets | 5424154 (array 0-7, small) | CPU, 16 cores/task | queued | 0 | outputs data/outputs/region2sil_{rows,summary}_<set>_co.json |
| 2026-11-29 | Ablation 1, visibility sweep (8 levels, 4 sets x 20 objects, TRELLIS + Hunyuan, seed 0): render 5424206 (CPU array), gen 5424207 (1x H100, afterok), score 5424208 (CPU array 0-31, afterok) | 5424206-8 | CPU + 1x H100 | queued | - | render_visibility.py; tags <set>_vis000..100; ids configs/ablation/ |
| 2026-11-29 | Ablation 2, guidance strength 1 and 10 (default 5), V + P, 4 sets x 20 objects, TRELLIS + Hunyuan, seed 0: gen 5424209 (1x H100), score 5424210 (CPU array 0-7, afterok) | 5424209-10 | 1x H100 + CPU | queued | - | m6_generate.py --cfg (new option; default unchanged); tags <set>_cfg1, <set>_cfg10 |
| 2026-11-29 | Ablation 3, scoring choices on existing outputs | - | login node, seconds | done | 0 | results/region2/metric_ablation.md (scripts/metric_ablation.py) |
| 2026-11-29 | Full visibility sweep: 11 sets x 8 levels; extra-set renders 5427247 (CPU), first-4 renders re-run 5427252 (5424206 failed: face-id maps need a GPU, now off); gen 5427265 (TRELLIS + Hunyuan, 4 sets) + 5427254 (TripoSR all 11 sets; TRELLIS + Hunyuan 7 extra sets); score all 88 tags 5427266. 5424207 / 5424208 / 5427253 / 5427255 cancelled (superseded) | 5427247-66 | CPU + 2x 1 H100 | queued | - | tags <set>_vis000..100 |
| 2026-11-29 | Extra ablations: guidance 2.5 / 7.5 (4 sets, V + P) and input resolution 128 / 64 px (6 sets, V, 3 models): gen 5427250 (1x H100), score 5427251 (CPU array 0-19) | 5427250-1 | 1x H100 + CPU | queued | - | degrade_inputs.py; tags <set>_cfg2p5/7p5, <set>_res128/64 |
| 2026-11-29 | Seed-spread analysis (existing rows) | - | login node | done | 0 | results/region2/seed_spread.md |
| 2026-11-30 | Vis sweep fix: 5427247_4 (table_3leg) failed, an object has no V camera (render_visibility.py now skips it). Re-ran that set 5427438; vis2 gen re-submitted 5427439 (5427254 never ran); scoring of all 88 tags re-submitted 5427440 (5427266 cancelled) | 5427438-40 | CPU + 1 H100 | queued | - | tags <set>_vis000..100 |
| 2026-11-30 | All overnight jobs done, 0 scoring errors (vis 88 tags, guidance 1/2.5/7.5/10, res 128/64, removal control 8 sets). Tables: scripts/ablation_results.py -> results/region2/ablations.md | 5424146-5427440 | - | done | 0 | results/region2/ablations.{md,json} |
| 2026-11-30 | Guidance follow-up: seeds 1-2 for g1/g10 on fiveleg_b, bottle_2neck, faucet_2spout, shortleg; g1/g10 seeds 0-2 on table_shortleg, chair_fatleg, table_5leg, chair_3leg (V only); score 16 tags | 5439910 (gen), 5439911 (score) | 1 H100 + CPU | queued | - | tags <set>_cfg1 / _cfg10 |
| 2026-11-30 | Check: true visibility of removed / shortened parts (ray casting on canon vs cf) at V/P/O and sweep cameras, 8 sets | 5439931 | CPU | queued | - | results/region2/removal_visibility_<set>.json |
| 2026-11-30 | Same check over all 200 candidate cameras per object (--all --n 400), to find truly hidden O cameras for removed parts | 5439957 | CPU | queued | - | results/region2/removal_visibility_<set>_all.json |
| 2026-11-30 | Re-shoot O for removals at truly hidden cameras (vis_canon <= 0.05 by ray casting), edited (O) + typical (C) from the same camera, 7 sets, 3 models x 3 seeds | 5439966 (render), 5439967 (gen), 5439968 (score) | CPU + 1 H100 | queued | - | tags <set>_o2 |
| 2026-12-01 | Multi-view conditioning: TRELLIS run_multi_image on two renders per object, M = V+P (both show the edit) and N = V+O (edit view + far side), 3 seeds, 25 sets in priority order; V/O/C single-view outputs linked beside them and the <set>_mv tag scored (m6_eval + region v2) | 5450304_0 (task 0 = shortleg_b, gate), 5450370 (tasks 1-24, afterok on task 0); post-processing 5450371 / 5450372 (CPU: region v2, contact sheets) | 1 H100 each | queued | - | scripts/mv_gen.sbatch, configs/sets/mv_sets.txt. First submission 5449967: task 0 got a GPU with 77 GB already in use by a stray process (OOM at model load, 3 attempts); array cancelled, scripts now check the GPU at start and requeue elsewhere |
| 2026-12-01 | Dose-response on new axes, same objects as the existing sets at weaker magnitudes: fatleg 1.3/1.6/2.0x (existing 2.6x), tallback 1.15/1.3x (1.6x), backtilt 10/20 deg (30 deg), neckoff 0.2/0.5 (0.8); full pipeline build -> cameras -> 3 models x 3 seeds -> eval | gen 5450383, 5450385, ..., 5450399 (odd ids, g15070306 excluded) with post-processing 5450384, ..., 5450400 (CPU, afterany) | 2 H100 each | queued | - | configs/sets/dose.txt; build_family --only. Earlier submissions: 5449968-76 cancelled before start; 5450150-58 all landed on g15070306 and died in Blender (System is out of GPU memory, ~45 s each) because the mirror still had the unpatched exp_run.sbatch; 5450293-301 and 5450305-13 cancelled (resubmitted with the hardened guard) |
| 2026-12-01 | Pre-flight for wave 4 (CPU): dry-build all nine dose sets as *_chk and compare with the base sets; synthetic two-view tag through m6_eval + score_region | 5450369 | CPU (16) | 12 min | 0 | PASSED: 9/9 dose builds, every object in its base set with the same part and sign (fatleg_m20 17/20, neckoff_m05 17/20 pass gates, others 20/20); synthetic M/N scored identical to V/O by m6_eval and score_region. scripts/preflight_wave4.sbatch; a concurrent login-node copy collided with it and was stopped |
| 2026-12-01 | Multi-view gate shortleg_b_mv: 240 two-view TRELLIS meshes (M, N x 3 seeds) 24.5 min, then m6_eval + region v2 on 600 meshes | 5450304_0 | 1 H100 | 2 h 37 min | 2.6 | contact sheet 5450371 (31 s, Blender renders cached by the job's own eval step were not needed: 8 objects x 10 renders) |
| 2026-12-01 | fiveleg_b_mv (array task 1) | 5450370_1 | 1 H100 | 2 h 02 min | 2.0 | gen 19.6 min; contact sheet 5450373 |
| 2026-12-01 | chair_fatleg_m13 / m16 / m20: build + cameras + 3 models x 3 seeds + eval; post-processing (region v2 + contact sheet) | 5450383 / 5450385 / 5450387; post 5450384 / 5450386 / 5450388 | 2 H100 | 1 h 41 / 1 h 33 / 1 h 25; post 48 / 44 / 41 min CPU | 9.3 | GPU guard reported 0 MiB at start on g15070406 |
| 2026-12-01 | chair_3leg_mv / table_3leg_mv / table_shortleg_mv (array tasks 2-4): two-view TRELLIS gen + m6_eval + region v2; post-processing re-run with the TripoSR-free contact sheet | 5450370_2 / _3 / _4; post 5451507_2-4 | 1 H100 | 1 h 27 / 1 h 09 / 0 h 46; post < 1 min each (renders cached) | 3.4 | all on g15070406; recomposed sheets for shortleg_b_mv, fiveleg_b_mv, chair_fatleg_m13/16/20: 5451525-8 (< 1 min each) |
| 2026-12-02 | chair_tallback_m115 / m130: build + cameras + 3 models x 3 seeds + eval; post-processing (region v2 + contact sheet) | 5450389 / 5450391; post 5451508 / 5451509 | 2 H100 | 1 h 18 / 1 h 15; post 34 / 31 min CPU | 5.1 | both pulled 2 Dec |
| 2026-12-02 | Two-view sets, array tasks 5-24 (bottle_2neck, faucet_2spout, onearm_b, eyeglasses_1lens, chair_fatleg, mug_2handle, lamp_2shade, table_5leg, mug_nohandle, chair_tallback, chair_backtilt, chair_cylleg, bottle_neckoff, faucet_spoutup, lamp_flipshade, eyeglasses_3lens, scissors_3blade, scissors_longblade, shortleg, onearm): gen + m6_eval + region v2; post-processing (contact sheets) | 5450370_5-24; post 5451507_5-24 | 1 H100 each, up to 3 at once | 41 min to 2 h 57 (shortleg, 240 meshes), 24.1 h in total, 00:42 to 13:22; posts under 1 min each | 24.1 | errors: 0 in every log; g15070406 except two tasks on g15070304. 2,283 two-view meshes over the 25 sets |
| 2026-12-02 | chair_backtilt_m10 / m20, bottle_neckoff_m02 / m05: build + cameras + 3 models x 3 seeds + eval; post-processing (region v2 + contact sheet) | 5450393 / 5450395 / 5450397 / 5450399; post 5451510 / 5451511 / 5451512 / 5451513 | 2 H100 | 1 h 21 / 1 h 23 / 1 h 01 / 0 h 54; post 34 / 34 / 27 / 25 min CPU | 9.3 | FAIL=0, errors: 0 in all four. Wave 4 complete: 29 GPU jobs, about 56 H100-hours, 172 objects x 3 models x 3 seeds for the nine dose sets; summary results/wave4/README.md |

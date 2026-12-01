# Metric B (2D silhouettes) vs v2 (3D region score), 29 Nov

Job 5416299 (score_region.py --sil, all 30 sets, 15,806 rows, 0 errors). Rows data/outputs/region2sil_rows_<tag>.json.
Both on the calibrated scale (1 = followed the image, 0 = typical). Primary region per set (added -> evidence_kept, removed/shortened -> prior_fill).

- Agreement over 204 (set x model x view) cells with n >= 5 objects: Pearson r = 0.95.
- Every V-vs-O-vs-C ordering in the headline holds under Metric B.
- Largest gaps: faucet_2spout / faucet_spoutup at V (Hunyuan v2 0.68 / 0.65, B 0.87 / 0.87): the outline of the spout is right, the surface less so.
- Metric B puts junk (sphere, box) near 0.5 (results/region2/probe_table.md), so it is a cross-check, not the headline.

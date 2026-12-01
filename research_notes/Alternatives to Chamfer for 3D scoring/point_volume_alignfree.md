# Geometric 3D shape-comparison metrics: point/surface, volumetric, alignment-free

Scope: metrics for checking whether a single-image-to-3D output (TripoSR, TRELLIS, Hunyuan3D) reproduces a small localized anomaly (extra/missing/shortened leg, removed armrest) or reverts to the canonical shape. Rendering-based descriptors (LFD) are out of scope (covered elsewhere). Researched 2026-11-23. Items marked **[unverified link]** are standard references whose arXiv ID I recall but did not re-check this session; items marked **[no arXiv]** are classic papers with no arXiv version.

## Q1. Chamfer variants and known critiques of CD

### Takeaway
CD (any L1/L2, squared or not) averages nearest-neighbour distances over all points, so a small missing or extra part moves it only in proportion to its surface share; it is also sensitive to how far outliers sit, not just whether they exist. The well-known variants (DCD, HyperCD, InfoCD, Learnable CD) were designed mainly as *training losses* for point-cloud completion; only DCD was proposed as an evaluation metric, and none was designed to isolate a local part difference.

### Cited Findings
- **Tatarchenko et al. 2019 (CVPR), "What Do Single-view 3D Reconstruction Networks Learn?"**: argue single-view networks mostly do recognition/retrieval, and that encoder-decoder methods are statistically indistinguishable from retrieval baselines ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
  - CD critique (their Fig. 9): two target chairs both "perfectly match the source chair in the lower part and are completely wrong in the upper part", F@1% is 0.56 for both, yet CD is 0.21 vs 0.15; "the CD measure can be significantly perturbed by the geometric layout of outliers. It is affected by how far the outliers are from the reference shape" ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
  - Their CD definition (appendix A.2) is the symmetric mean of squared L2 nearest-neighbour distances ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
  - IoU critique: low-to-mid IoU is a poor similarity indicator (an IoU of 0.59 still allows considerable deviation), and for solid voxels "the IoU is dominated by the interior parts of objects" ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
  - Recommendation: F-score = harmonic mean of precision (fraction of reconstructed points within d of GT) and recall (fraction of GT points within d of reconstruction), with d as a fraction of the reconstructed volume's side length; they recommend "thresholds of 1% and below" because at 2% F-score saturates to mIoU-like levels; they sample 10K surface points ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
  - They note precision and recall analysed separately give extra insight; AtlasNet "rarely completely misses parts ... but tends to produce poorly localized parts", which shows up only at strict thresholds ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
- **Density-aware Chamfer Distance (DCD), Wu et al., NeurIPS 2021** ([arXiv:2111.12702](https://arxiv.org/abs/2111.12702)):
  - Formula: d_DCD = 1/2 [ mean_{x in S1} (1 - (1/n_ŷ) exp(-α ||x - ŷ||)) + mean_{y in S2} (1 - (1/n_x̂) exp(-α ||y - x̂||)) ], where ŷ is x's nearest neighbour and n_ŷ is how many points query ŷ; α = 1000 for evaluation, 40 to 100 for training; bounded in [0, 1] ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
  - Claims: more sensitive than CD to density mismatch, "stricter with detailed structures", much cheaper than EMD, bounded so outlier shapes do not dominate test-set averages; in their analysis the top 50% of shapes contribute about 80% of accumulated CD ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
  - Cost: nearest-neighbour based like CD; timing table shows DCD about 0.013 vs EMD 0.24 to 0.36 (units not stated) ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
  - Critiques of EMD in the same paper: needs |S1| = |S2|, global focus can overlook fine local detail, matched pairs can be far apart, can favour compact over-smoothed shapes ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
  - It does not separately analyse missing parts ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
- **Hyperbolic CD (HyperCD)**, Lin et al., ICCV 2023; extended version Dec 2024: computes CD through an arccosh-type transform so that, in backprop, well-matched (small-distance) pairs get higher weight and outliers are down-weighted; a training loss for completion, also applied to single-image reconstruction and upsampling in the extended version ([arXiv:2412.17951](https://arxiv.org/abs/2412.17951); [ICCV 2023](https://openaccess.thecvf.com/content/ICCV2023/html/Lin_Hyperbolic_Chamfer_Distance_for_Point_Cloud_Completion_ICCV_2023_paper.html)).
- **InfoCD**, Lin et al., NeurIPS 2023: contrastive CD loss; minimizing it maximizes a lower bound on mutual information between the underlying surfaces; motivated by CD outlier sensitivity ([NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f2ea1943896474b7cd9796b93e526f6f-Abstract.html)). I could not find an arXiv version.
- **Learnable Chamfer Distance (LCD)**, Huang et al., Pattern Recognition Letters (arXiv Dec 2023): keeps static CD matching but learns per-point weights adversarially to focus on shape defects ([arXiv:2312.16582](https://arxiv.org/abs/2312.16582)). As a learned, adversarial metric it is not a fixed evaluation score.
- **Weighted CD via loss distillation** (2024) also defines HyperCD with an arccosh distance ([arXiv:2409.06171](https://arxiv.org/abs/2409.06171)).
- **GeoCD** (2025): differentiable local approximation of a *geodesic* Chamfer distance ([arXiv:2506.23478](https://arxiv.org/abs/2506.23478)). Not read in detail.
- **"Rethinking Metrics and Diffusion Architecture for 3D Point Cloud Generation"** (Nov 2025): argues CD-based metrics "lack robustness against defects and fail to capture geometric fidelity and local shape consistency"; proposes rigid alignment before distance computation and replacing CD with DCD ([arXiv:2511.05308](https://arxiv.org/abs/2511.05308)).
- **"On the Structural Failure of Chamfer Distance in 3D Shape Optimization"** (2026): optimizing CD directly can give worse CD than not optimizing it, but the authors state CD "remains a valid evaluation metric; the failure ... is specific to its use as an optimization objective" ([arXiv:2603.09925](https://arxiv.org/html/2603.09925)).
- TouchSDF reports shapes with visibly worse reconstructions getting better (lower) CD, attributing it to CD's point-wise focus over distribution ([arXiv:2311.12602](https://arxiv.org/abs/2311.12602)).
- Textured-geometry metric paper (2025): CD-like shape fidelity metrics "are still not aligning with human perception well" ([arXiv:2512.01380](https://www.arxiv.org/pdf/2512.01380)).

### Inferences
- L1 vs L2 and squared vs non-squared only change how far-away errors are weighted. Squared CD amplifies large errors (a misplaced leg far from any GT surface), non-squared is closer to a mean absolute deviation. Neither fixes the core problem for this project: the anomaly region is a small fraction of total surface, so its contribution to the global mean is diluted by the shared shape. That is consistent with the narrow PDR band in CLAUDE.md (identical-to-M_cf about 0.35, identical-to-M_canon about 0.64).
- The Tatarchenko Fig. 9 point cuts both ways here: CD responds to *where* a wrong leg sits (distance), F-score only to *whether* points are within d. For "is the 5th leg present", a thresholded, count-based score (recall on the anomaly region) is the more interpretable signal.
- DCD's density weighting could help with "extra" parts (output has points where GT has none, those GT neighbours get queried many times) but it is still a whole-shape average; I found no evidence it isolates small parts.
- HyperCD/InfoCD/LCD are losses; using them as evaluation scores would add tunable hyperparameters without published evidence of better sensitivity to small parts.

### Gaps
- No paper found that quantifies CD sensitivity as a function of the fraction of surface area changed (e.g. one chair leg). This would need to be measured directly (e.g. CD(M_cf, M_canon) vs anomaly-area fraction on our own data).
- InfoCD arXiv ID not found.

## Q2. EMD, Hausdorff (partial/percentile), F-score@τ, normal consistency, accuracy/completeness split: which is most sensitive to a missing/extra thin part?

### Takeaway
For a missing or extra thin part, the one-sided, thresholded measures are the most direct: a missing leg lowers **recall/completeness** (GT points with no output point within τ), an extra leg lowers **precision/accuracy**. Hausdorff (max) is maximally sensitive but reacts to any single stray point; percentile Hausdorff trades this off. EMD is global and expensive and is reported to overlook fine local detail.

### Cited Findings
- F-score definition, precision = accuracy, recall = completeness, threshold as a fraction of object size, 1% or below recommended ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
- EMD: needs equal-size sets, O(n^2) to O(n^3) assignment in practice (approximated with ε = 0.004 and 3000 iterations in DCD's experiments), global focus can miss local detail, can favour over-smoothed shapes ([ar5iv 2111.12702](https://ar5iv.labs.arxiv.org/html/2111.12702)).
- Sliced Wasserstein as a cheaper OT alternative to EMD/CD for point clouds; used for autoencoders, generation, registration ([arXiv:2102.04014](https://arxiv.org/abs/2102.04014)).
- Normal consistency (Occupancy Networks): mean absolute dot product between normals in one mesh and normals at nearest neighbours in the other; estimated (with IoU and Chamfer-L1) from 100k surface samples and a KD-tree ([arXiv:1812.03828](https://arxiv.org/abs/1812.03828); [ONet supplement](https://www.cvlibs.net/publications/Mescheder2019CVPR_supplementary.pdf)).
- TRELLIS reports CD and F-score for "overall shape accuracy" and PSNR/LPIPS of rendered *normal maps* for surface detail ([arXiv:2412.01506](https://arxiv.org/abs/2412.01506)).
- One-sided Hausdorff is established in shape completion: Unidirectional Hausdorff Distance (UHD) from the partial input to the completion measures input fidelity, introduced with MMD/TMD by Wu et al. 2020 ([arXiv:2003.07717](https://arxiv.org/abs/2003.07717)); reused in ShapeInversion ([arXiv:2104.13366](https://arxiv.org/abs/2104.13366)), IMLE completion ([arXiv:2106.16237](https://arxiv.org/abs/2106.16237)), ShapeFormer ([arXiv:2201.10326](https://arxiv.org/abs/2201.10326)), KTNet ([arXiv:2111.11976](https://arxiv.org/abs/2111.11976)), RealDiff ([arXiv:2409.10180](https://arxiv.org/abs/2409.10180)); some use squared-distance versions.
- Partial / percentile Hausdorff (k-th ranked distance instead of max) goes back to Huttenlocher, Klanderman, Rucklidge, "Comparing images using the Hausdorff distance", IEEE TPAMI 1993 **[no arXiv; not re-checked this session]**.

### Inferences
- Sensitivity ranking for one missing leg (my reasoning, not from a paper):
  1. **One-sided completeness restricted to the anomaly region** (our violation recall@τ, or mean/percentile GT-to-output distance over anomaly points): signal is the full effect, not diluted.
  2. **One-sided Hausdorff / high percentile (e.g. 95th or 99th) of GT-to-output distances**: a missing leg produces a cluster of large distances; max is equally triggered by noise, a high percentile is more robust if the leg's points exceed (100 - p)% of samples. With a leg at a few % of surface area, p must be above 100 minus that share.
  3. **Global recall / F-score at strict τ**: drops by about the anomaly's area fraction; detectable but small and mixed with reconstruction noise.
  4. **Global CD / normal consistency / EMD**: diluted further; EMD also forces mass transport that spreads the error.
- For an *extra* leg the mirror holds: precision restricted to the region where M_cf has the leg (output points near the 5th leg location), or output-to-GT distances there.
- For a *shortened* leg, the difference is a thin sliver at the leg tip; region-restricted distance at a τ below the shortening length is needed, and τ must exceed alignment noise (see Q5).
- Normal consistency is mostly a surface-quality measure; a missing cylinder-like leg removes normals in all directions, so its effect is again proportional to area share.

### Gaps
- No published comparison found of EMD vs CD vs F-score vs Hausdorff specifically on missing thin parts.

## Q3. Volumetric metrics: voxel/occupancy IoU, SDF/UDF distances, thin structures, resolution, watertightness

### Takeaway
Volumetric IoU needs inside/outside tests, hence watertight meshes, and for solids it is dominated by interior volume; a thin leg has tiny volume, so IoU is nearly blind to it unless the grid is fine and the IoU is computed locally. Surface-based measures are preferred in the literature for this reason.

### Cited Findings
- Occupancy Networks evaluate with volumetric IoU, Chamfer-L1 and normal consistency; GT meshes were made watertight with Stutz et al.'s code to allow inside tests; baselines' GT points were sampled from the watertight mesh for fairness ([arXiv:1812.03828](https://arxiv.org/abs/1812.03828)).
- Tatarchenko: IoU is dominated by interior parts, so even high IoU may poorly reflect surface similarity; no straightforward IoU for point clouds; they compute IoU at 128^3 voxels ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
- Watertight conversion of raw meshes is expensive and "often degrades fine details" (noted in SDF-pipeline papers) ([arXiv:2503.21732](https://arxiv.org/abs/2503.21732); [arXiv:2505.14521](https://arxiv.org/abs/2505.14521)).
- Output mesh properties of the three models:
  - TripoSR: isosurface via Marching Cubes from the NeRF/triplane field; grid resolution not stated in the paper ([arXiv:2403.02151](https://arxiv.org/html/2403.02151)).
  - TRELLIS: FlexiCubes on a dense grid, output resolution 256^3 (64^3 latent upsampled), mesh from the 0-level isosurface ([arXiv:2412.01506](https://arxiv.org/abs/2412.01506)).
  - Hunyuan3D 2.0: ShapeVAE predicts an SDF, mesh via marching cubes ([arXiv:2501.12202](https://arxiv.org/abs/2501.12202)).

### Inferences
- Rough scale: a chair leg of 2 to 3% of the longest side in width occupies only a few voxels across at 128^3 (about 2.5 to 4 voxels) and 5 to 8 at 256^3; voxelization errors at its boundary are a large share of its volume, so IoU noise on the leg can be comparable to its signal. A local IoU computed only inside a box around the anomaly is the only volumetric option that could work.
- Isosurfaces from marching cubes / FlexiCubes are usually closed but can have open boundaries at grid edges, small floating components, or double/internal surfaces; whether our outputs are watertight is an empirical question (check with `trimesh.is_watertight` on our outputs). PartNet/procedural GT may not be watertight either.
- SDF/UDF distances (e.g. comparing sampled SDF values on a grid) inherit the same watertightness need for SDF; UDF avoids it but then behaves like a surface distance. I found no evaluation paper showing they are more sensitive to thin parts than surface distances.

### Gaps
- No source found measuring volumetric IoU sensitivity to thin structures vs resolution in single-view reconstruction.
- Did not verify the TripoSR marching-cubes resolution (repo default) or Hunyuan3D post-processing (floater removal, decimation).

## Q4. Alignment-free / invariant descriptors (SH, D2, spectral, Gromov-Wasserstein/Hausdorff, persistence)

### Takeaway
Global invariant descriptors were built for retrieval of whole shapes and deliberately discard fine detail; they are poor detectors of one extra leg. The exceptions are correspondence-based intrinsic *difference* operators (functional-map shape differences), which localize where two shapes differ, and Gromov-Wasserstein, which is pose-invariant but expensive and non-convex.

### Cited Findings
- **Gromov-Wasserstein** (Mémoli, Found. Comput. Math. 2011): objects as metric measure spaces; distance measures how far two mm-spaces are from isomorphism; numerically a non-convex problem, solved to local minima by alternating linear programs ([DOI 10.1007/s10208-011-9093-5](https://link.springer.com/article/10.1007/s10208-011-9093-5)) **[no arXiv]**. Mémoli also gives a spectral variant using heat kernels with a hierarchy of lower bounds trading discrimination for compute (same search results; not read directly).
- Polynomial-time relaxation of Gromov-Hausdorff ([arXiv:1610.05214](https://arxiv.org/abs/1610.05214)).
- Statistical test for pose-invariant object discrimination based on GW (Weitkamp et al.) ([arXiv:2006.12287](https://arxiv.org/abs/2006.12287)).
- GW between spheres (theory) ([arXiv:2306.10586](https://arxiv.org/abs/2306.10586)).
- **Functional-map shape differences** (Rustamov, Ovsjanikov, Azencot, Ben-Chen, Chazal, Guibas, SIGGRAPH/TOG 2013): a linear operator derived from a map between shapes that gives "detailed information about the location and nature of differences", more informative than a scalar similarity, and can localize differences on the shapes ([PDF](https://www.lix.polytechnique.fr/~maks/papers/map_exploration.pdf); [HAL](https://hal.archives-ouvertes.fr/hal-00923609)) **[no arXiv]**.
- Classic descriptors I did not re-verify this session (cite with care, all **[no arXiv]**): spherical harmonic rotation-invariant descriptors (Kazhdan, Funkhouser, Rusinkiewicz, SGP 2003); D2 shape distributions (Osada, Funkhouser, Chazelle, Dobkin, ACM TOG 2002); Shape-DNA, Laplace-Beltrami spectrum (Reuter, Wolter, Peinecke, CAD 2006); Heat Kernel Signature (Sun, Ovsjanikov, Guibas, SGP 2009).

### Inferences
- D2 (histogram of pairwise point distances): adding a leg adds a few % of points, shifts the histogram slightly; also changes with scale normalization. Expected weak signal, comparable dilution to CD, and no localization.
- Spherical-harmonic energy descriptors: rotation invariant by discarding phase; low-order bands capture coarse shape. A thin leg sits mostly in high frequencies, which are usually truncated.
- Laplace-Beltrami spectrum (Shape-DNA): eigenvalues depend on topology and connectivity. A new leg attached to the seat changes the mesh intrinsically, so low eigenvalues can shift, but generated meshes often have noise, floaters and topological defects that also shift the spectrum, likely swamping the signal. Requires clean manifold meshes.
- HKS is a per-point descriptor: could highlight a region (e.g. leg tips as extremities) but needs correspondence to compare.
- GW / GH: pose-invariant, so would remove the alignment noise problem, but it is a global distance with the same dilution issue and a costly non-convex solve on thousands of points.
- Persistence diagrams (briefly): an extra leg adds an extra extremity / 0-dim feature under a height or geodesic filtration, so in principle countable; I did not research this further.
- Practical conclusion: for this project, alignment-free descriptors are better used as a sanity check than as the main score; the strongest local signal still comes from aligned, region-restricted distances.

### Gaps
- No empirical study found that tests these descriptors' ability to detect a single added/removed part.
- Did not verify arXiv status or exact venues for Kazhdan 2003, Osada 2002, Reuter 2006, Sun 2009, Huttenlocher 1993.

## Q5. Alignment practice in 3D generation evaluation and its noise

### Takeaway
Single-image-to-3D papers commonly normalize scale, search rotations by brute force for lowest CD, then refine with ICP, and score CD/F-score on about 10K points; thresholds and normalization conventions differ across papers. No paper I found reports how much variance the alignment step itself adds.

### Cited Findings
- TripoSR: GSO and OmniObject3D, each filtered to about 300 objects; 10K points; "We linearly search the rotation angle by optimizing for the lowest CD" then ICP; F-score at 0.1/0.2/0.5 with units unstated; no scale normalization described ([arXiv:2403.02151](https://arxiv.org/html/2403.02151)).
- SPAR3D: follows TripoSR curation of GSO, normalizes prediction and GT, brute-force alignment, ICP refinement ([arXiv:2501.04689](https://arxiv.org/abs/2501.04689)) (from search snippet, not full read).
- Cue3D (2025): removes internal surfaces using ambient occlusion before alignment, then ICP, then CD/F-score ([arXiv:2511.22121](https://arxiv.org/abs/2511.22121)) (snippet).
- Coarse3D (2026): Umeyama alignment, F-score threshold 1% of GT scale ([arXiv:2610.41231](https://arxiv.org/abs/2610.41231)) (snippet).
- A 2026 part-generation paper: normalizes to [-1, 1]^3, ICP, F-score threshold 0.1 ([arXiv:2610.31671](https://arxiv.org/abs/2610.31671)) (snippet).
- Fast-SAM3D (2026): F-score τ = 0.05, ICP for rotation error ([arXiv:2602.05293](https://arxiv.org/abs/2602.05293)) (snippet).
- "Rethinking Metrics ... Point Cloud Generation" adds rigid alignment before distance computation because unaligned CD misleads ([arXiv:2511.05308](https://arxiv.org/abs/2511.05308)).
- Tatarchenko set thresholds relative to the reconstructed volume size and found the 1% vs 2% choice changes conclusions ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).

### Inferences
- Alignment that minimizes CD to a target is itself biased toward that target. If the output is aligned to M_cf and separately to M_canon (or to one of them only), PDR can be shifted by the alignment choice alone. Safer: align once to a reference that does not favour either (e.g. the shared, non-anomalous region, or the union), then score both distances with the same pose.
- ICP on a shape with one extra leg can rotate/translate slightly to "share" the extra leg; restricting ICP correspondences to the shared region avoids pulling the pose toward or away from the anomaly.
- Alignment noise sets a floor on usable τ: τ for anomaly recall should be several times the residual alignment error measured on the shared region (that residual can be measured per object).
- Scale normalization by longest side changes if the anomaly changes the bounding box (e.g. a shortened leg changes height). Normalizing on the shared region avoids this.

### Gaps
- No paper found quantifying alignment-induced variance in CD or F-score for generated meshes.
- InstantMesh, LRM, DISN, Mesh R-CNN evaluation sections not read this session. Their arXiv IDs as I recall them **[unverified link]**: LRM [arXiv:2311.04400](https://arxiv.org/abs/2311.04400), InstantMesh [arXiv:2404.07191](https://arxiv.org/abs/2404.07191), DISN [arXiv:1905.10711](https://arxiv.org/abs/1905.10711), Mesh R-CNN [arXiv:1906.02739](https://arxiv.org/abs/1906.02739), PSGN/Fan et al. (EMD/CD losses) [arXiv:1612.00603](https://arxiv.org/abs/1612.00603), MSN auction EMD [arXiv:1912.00280](https://arxiv.org/abs/1912.00280).

## Q6. Asymmetric / one-sided distances restricted to a region

### Takeaway
One-sided distances are standard in shape completion (UHD from the partial input to the completion), and the precision/recall split of F-score is a one-sided decomposition. I found no paper that defines a completeness score restricted to a *user-chosen GT sub-region* for counterfactual evaluation; our violation recall@τ appears to be a straightforward but non-standard extension.

### Cited Findings
- UHD (one-sided Hausdorff from partial input to completion) as fidelity metric ([arXiv:2003.07717](https://arxiv.org/abs/2003.07717)); description as "how well the partial shape is enclosed by the generated complete shape" ([arXiv:2106.16237](https://arxiv.org/abs/2106.16237)); max-min distance from partial cloud to completed cloud ([arXiv:2311.11184](https://arxiv.org/abs/2311.11184)).
- Precision/recall decomposition of F-score as accuracy vs completeness ([arXiv:1905.03678](https://arxiv.org/abs/1905.03678)).
- Functional-map shape differences localize where two shapes differ (correspondence-based, intrinsic) ([PDF](https://www.lix.polytechnique.fr/~maks/papers/map_exploration.pdf)).

### Inferences
- Natural region-restricted family for this project, all computed with one shared pose:
  - Missing-part test (anomaly present in M_cf, absent in M_canon): over GT points in the anomaly region A, report recall@τ, mean and 90th/95th percentile of distance to the output.
  - Extra-part test: over output points within a neighbourhood of A, compare distance to M_cf vs to M_canon (a local, signed preference instead of a global PDR).
  - A local PDR: PDR_A = d_A(out, M_cf) / (d_A(out, M_cf) + d_A(out, M_canon)), with d_A restricted to points in or near A, removes the shared-shape dilution.
  - Control: the same statistics on a random non-anomalous region of equal area to give a reconstruction-quality baseline, separating "generally bad reconstruction" from "missed the anomaly".
- Sweeping τ (a curve rather than one threshold) avoids the arbitrary-tolerance critique.

### Gaps
- No prior work found on region-restricted completeness for counterfactual/anomaly evaluation in 3D generation; a broader search (e.g. part-level metrics in PartNet-based generation papers, or anomaly detection on point clouds) may find closer precedents.

# Structural, topological and region-localized metrics for comparing 3D shapes

Scope: metrics that can tell whether an image-to-3D output (TripoSR / TRELLIS / Hunyuan3D, unsegmented, often one fused connected component) reproduced a small localized anomaly (5th leg, removed armrest, shortened leg, extra handle, bite) present in M_cf, or regressed to M_canon. We have part-segmented GT for both M_cf and M_canon, differing only in a small region.

Research budget note: 15 search/fetch calls. Items marked "(from search snippet only)" were not read beyond the abstract or search summary. Items marked "(memory, unverified)" are from prior knowledge and had no source fetched in this session; the report writer should treat them as leads, not facts.

## Q1. Part counting on unsegmented output meshes

### Takeaway
No off-the-shelf method reliably counts parts on fused generated meshes; the practical options are (a) zero-shot / class-agnostic 3D part segmenters (PartField, SAMPart3D, P3-SAM, Point-SAM, PartSLIP/PartSLIP++, Find3D, PartDistill), (b) curve skeletons (mean curvature skeleton, Coverage Axis) and counting skeleton branches, and (c) a hand-built cross-section test (slice below the seat, count 2D blobs), for which no chair-specific validated literature was found. None of the segmenters reports accuracy specifically on fused outputs from image-to-3D models, so a small manual validation on our own outputs would be needed.

### Cited Findings
**Connected components**
- Not literature-backed here; see Inferences. Connected-component count fails whenever outputs are fused into one component (the stated situation).

**Zero-shot / low-shot 3D part segmentation**
- PartSLIP (Liu et al., CVPR 2023): uses GLIP on multi-view renders of a point cloud plus 2D-to-3D label lifting; evaluated on PartNet and PartNet-Mobility; introduces PartNet-Ensembled (PartNetE). Needs text part names; few-shot or zero-shot. [arXiv:2212.01558](https://arxiv.org/abs/2212.01558)
- PartSLIP++ (Zhou et al.): replaces PartSLIP's heuristic 2D-to-3D conversion with SAM masks and a modified EM; reports 60.8 vs 57.9 mIoU over released PartSLIP checkpoint on 45 PartNet-E categories. Produces instance masks, which is what counting needs. [arXiv:2312.03015](https://arxiv.org/abs/2312.03015)
- PartDistill (Umam et al.): cross-modal distillation from 2D VLMs into a 3D part segmenter; reports >15% and >12% higher mIoU on ShapeNet-Part and PartE than prior methods (from search snippet only). [arXiv:2312.04016](https://arxiv.org/abs/2312.04016)
- SAMPart3D (Yang et al.): zero-shot, multi-granularity part segmentation without a preset label list, via per-shape distillation from 2D foundation models; introduces PartObjaverse-Tiny benchmark. Per-shape distillation implies non-trivial per-object cost (from search snippet only). [arXiv:2411.07184](https://arxiv.org/abs/2411.07184)
- Find3D ("Find Any Part in 3D"): open-world, free-form text-queryable part segmentation trained contrastively on labeled 3D assets; claims 260% mIoU improvement and 6x-300x speedup over baselines (v2). Text-query could localize "leg" regions but gives semantic masks, not necessarily instances (from search snippet only). [arXiv:2411.13550](https://arxiv.org/abs/2411.13550)
- PartField (NVIDIA, 2025): feedforward model predicting per-point part feature fields, class-agnostic, no templates or text; clusters features into parts at chosen granularity; reports up to 20% more accurate and often orders of magnitude faster than other class-agnostic methods (from search snippet only). [arXiv:2504.11451](https://arxiv.org/abs/2504.11451)
- Point-SAM (Zhou, Gu, Chiang, Xiang, Su; ICLR 2025): promptable SAM-style transformer for point clouds with a Voronoi tokenizer, trained on PartNet/ScanNet parts plus SAM pseudo-labels; reports zero-shot transfer and zero-shot 3D instance proposals. Code: github.com/zyc00/Point-SAM. [arXiv:2406.17741](https://arxiv.org/abs/2406.17741)
- P3-SAM (Tencent Hunyuan, 2025): native 3D point-promptable part segmentation trained on 3D part supervision alone (no 2D SAM), aimed at fully automatic decomposition of arbitrary objects. Relevant because it comes from the Hunyuan3D group and targets generated assets (from search snippet only). [arXiv:2509.06784](https://arxiv.org/abs/2509.06784)
- SegGraph (2025) benchmarks PartSLIP++ and PartDistill as baselines (both GLIP+SAM based) for few-shot part segmentation. [arXiv:2512.16143](https://arxiv.org/abs/2512.16143)
- PartNet: ~574k part annotations over 26,671 ShapeNet models in 24 categories, with fine-grained, hierarchical and instance segmentation benchmarks; the source of our GT parts. [arXiv:1812.02713](https://arxiv.org/abs/1812.02713)

**Skeletonization / medial axis (limb counting)**
- Mean Curvature Skeletons (Tagliasacchi, Alhashim, Olson, Zhang; SGP 2012, CGF 31(5):1735-1744): curve skeleton by mean-curvature-flow contraction. Not on arXiv as far as found. CGAL ships it (Surface_mesh_skeletonization), but it requires a triangulated mesh **without borders** (watertight-ish). [paper PDF](https://projet.liris.cnrs.fr/imagine/pub/proceedings/SGP-2012/pdf/v31i5pp1735-1744.pdf); [CGAL docs](https://doc.cgal.org/5.6/Surface_mesh_skeletonization/index.html)
- Tagliasacchi survey "Skeletal Representations and Applications" (medial vs curve skeletons). [arXiv:1301.6809](https://arxiv.org/abs/1301.6809)
- Coverage Axis (Dou et al., 2021/2022): medial-axis approximation posed as set cover (fewest inner medial balls covering all surface points). [arXiv:2110.00965](https://arxiv.org/abs/2110.00965)
- Coverage Axis++ (Wang, Dou et al., SGP 2024): faster; reports 5.362% reconstruction error in 2.9 s vs 6.574% in 236.1 s for Coverage Axis on average. Note one arXiv version (v4) is marked withdrawn; v7 is the SGP version. [arXiv:2401.12946](https://arxiv.org/abs/2401.12946)

**Horizontal cross-sections / leg counting**
- No chair leg-counting-by-slicing paper was found. Closest method analogues: ISPRS 2016 street-furniture decomposition projects point clouds to the horizontal plane and uses slice cutting with connected-components analysis to extract poles [ISPRS Annals III-3](https://isprs-annals.copernicus.org/articles/III-3/193/2016/isprs-annals-III-3-193-2016.pdf); OAGM 2014 partitions indoor scans into horizontal slices with 2D segmentation per slice [arXiv:1404.4942](https://arxiv.org/abs/1404.4942).
- A student project (Stanford CURIS poster, not peer reviewed) counts chair parts with a PointNet-style regressor and shows a failure "Complex leg model (pred: 5 target: 4)", i.e. learned leg counting confuses 4 vs 5. [poster](https://lzhu21.github.io/portfolio/Lucy%20Zhu%20-%20lzhu21%20Poster.pdf)

### Inferences
- Sensitivity: an instance-level segmenter or a skeleton branch count gives a discrete signal (4 vs 5 legs) that Chamfer cannot; but each adds its own error rate, so the evaluation needs a measured confusion rate on GT M_cf vs M_canon renders/meshes first (positive control: does the counter say 5 on M_cf and 4 on M_canon?).
- Fused outputs: connected components fail outright; skeletons still branch on fused legs (legs are thin protrusions) but are sensitive to webbing between close legs and to noise spurs; segmenters trained on clean CAD parts (PartNet) may merge fused legs. Cross-section counting is robust to fusion above the slice height as long as legs are separate at the slice; it fails for pedestal/swivel bases and where generated legs are webbed together near the floor.
- Alignment: slicing needs an up-axis and floor estimate (our 24-pose + ICP alignment to GT gives that); skeleton and segmentation counts are alignment-free.
- Cost: slicing and connected components are milliseconds; Coverage Axis++ seconds; MCF skeleton seconds but needs watertight remeshing of generated outputs; SAMPart3D per-shape distillation is the most expensive; PartField / Point-SAM / P3-SAM feedforward and cheap on a GPU.
- Generalization beyond legs: slicing works for legs only; a mug's second handle is a genus change (see Q2) and a bite is a missing volume (see Q4), so a single counting method will not cover all anomaly types.

### Gaps
- No source found reporting zero-shot part-segmentation accuracy on outputs of TripoSR/TRELLIS/Hunyuan3D (fused, noisy meshes). The P3-SAM and PartField papers may contain results on generated assets; not checked in full text.
- No peer-reviewed leg-counting-by-slicing method found for chairs; this would be a custom metric and should be described as such.
- Exact numbers for PartField, SAMPart3D, Find3D, P3-SAM were taken from search summaries, not the papers.

## Q2. Topology: Betti numbers, genus, persistent homology

### Takeaway
Betti numbers / genus give an exact count of handles and holes (a mug with 2 handles has genus 2 vs 1; a chair with a 5th leg touching floor-frame stretchers can add loops), and persistent homology gives a multi-scale, noise-tolerant version. Existing literature uses these mainly as losses or priors (topology-aware reconstruction and segmentation), not as anomaly-fidelity evaluation metrics, so using them for scoring is an adaptation.

### Cited Findings
- Waibel et al. 2022, "Capturing Shape Information with Multi-Scale Topological Loss Terms for 3D Reconstruction": topology loss on cubical complexes with an optimal-transport distance between persistence diagrams; argues Betti numbers alone are just feature counts, so persistence diagrams give a multi-scale view; applied to SHAPR (3D cell shapes from 2D microscopy). [arXiv:2203.01703](https://arxiv.org/abs/2203.01703)
- STITCH (Jignasu et al.): differentiable persistent homology loss for neural implicit surface reconstruction enforcing a single 2-manifold (topology constraint). [arXiv:2412.18696](https://arxiv.org/abs/2412.18696)
- Topology-Aware Latent Diffusion for 3D Shape Generation: computes persistent homology on SDFs to get Betti numbers and persistence diagrams and uses them to condition generation (i.e. Betti numbers on SDFs are computable at scale). [arXiv:2401.17603](https://arxiv.org/abs/2401.17603)
- Stucki et al., "Efficient Betti Matching Enables Topology-Aware 3D Segmentation via Persistent Homology": Betti matching loss for 3D volumes; Betti matching is a spatially matched comparison of persistence features, closer to "is the right hole in the right place" than raw Betti counts. [arXiv:2407.04683](https://arxiv.org/abs/2407.04683)

### Inferences
- What it measures and sensitivity: b0 (components), b1 (tunnels/handles, = genus for closed surfaces), b2 (voids). A 2nd mug handle changes b1 by +1; a removed armrest that formed a loop with seat and back changes b1 by -1; an added free-standing leg changes b1 only if it connects to a stretcher or the seat at two places; a shortened leg or a bite usually changes nothing. So topology is decisive for handle-type anomalies and blind to length/volume anomalies.
- Fused outputs: generated meshes often contain spurious tiny handles (webbing between close parts, self-intersections) and are non-watertight; raw genus is therefore unreliable. Compute on a voxelized/SDF occupancy at a fixed resolution and use persistence with a minimum lifetime threshold, or compare persistence diagrams (bottleneck/Wasserstein) against both M_cf and M_canon.
- Alignment: Betti numbers are alignment-invariant; persistence diagrams from a sublevel-set filtration (e.g. height) need alignment.
- Cost: cubical persistent homology on a 64^3 to 128^3 grid is seconds with standard libraries (e.g. GUDHI, cubical ripser; memory, unverified for exact timings).

### Gaps
- No paper found that uses Betti numbers or persistence as an evaluation metric for single-image 3D reconstruction fidelity of specific structural features. "TopoNet" as a 3D shape topology paper was not located; the name is used by unrelated works (memory, unverified) and should not be cited without a link.

## Q3. Graph / structure comparison

### Takeaway
Structure-aware representations (PartNet hierarchies, StructureNet n-ary part graphs) exist and give a natural target for graph comparison (part count, adjacency, symmetry relations), but using them on outputs requires first segmenting the output into parts (Q1), which is the bottleneck. No standard "part graph edit distance" metric for reconstruction evaluation was found.

### Cited Findings
- StructureNet (Mo et al., SIGGRAPH Asia 2019 / TOG): hierarchical n-ary part graphs with horizontal edges for relations such as symmetry and adjacency between siblings; trained on PartNet (e.g. 5K chairs); handles variable numbers of children, so "5 legs" is representable. [arXiv:1908.00575](https://arxiv.org/abs/1908.00575)
- PartNet provides hierarchical part annotations (fine-grained, hierarchical, instance), the source for GT part graphs of M_cf and M_canon. [arXiv:1812.02713](https://arxiv.org/abs/1812.02713)

### Inferences
- A cheap structural metric that avoids graph matching: compare counts per semantic part type (legs, arms, handles) from a segmenter, scored as match-to-M_cf vs match-to-M_canon. Full graph edit distance between output and GT part graphs is NP-hard in general but small for chairs (about 5-15 parts).
- Failure mode: if the segmenter merges fused parts, the graph loses nodes and looks canonical even when the geometry is anomalous; so structural metrics must be validated on GT meshes and on renders of GT first.

### Gaps
- Did not find a published "part graph edit distance" evaluation metric for 3D generation. Shape-grammar-based evaluation was not searched in depth (budget).

## Q4. Region-localized / change-detection metrics

### Takeaway
Two literatures directly fit our "small difference region" setup: (1) 3D editing benchmarks (2025-2026) that score the edit region and the preserved region separately, and explicitly warn that whole-object scores are dominated by the unchanged region so a do-nothing baseline scores well; (2) remote-sensing point-cloud change detection (M3C2, C2C, Siamese KPConv) that computes signed local distances along normals. The editing-benchmark recipe (restrict Chamfer/F-score/IoU to the edit mask, sanity-check with a no-op/source-copy baseline) maps almost one-to-one onto our "is the output closer to M_cf or M_canon inside the difference region" question.

### Cited Findings
**3D editing evaluation**
- EditHero (Yu et al., Oct 2026): benchmark for long-horizon part-level 3D editing; abstract says non-agentic methods "often miss the requested change and disturb regions that should stay fixed" while LLM/VLM agents preserve unedited parts better. The abs page gave no metric definitions; a search summary states it scores the edit region and unchanged region separately and uses a no-op baseline because whole-object scores can be won by returning the input (search snippet only, not verified in the PDF). [arXiv:2610.02298](https://arxiv.org/abs/2610.02298)
- Omni3DEdit (2026, project-page appendix): "Preserve CD" from points sampled on mesh faces in the non-edited region, Region-F1 for edit locality, source-copy baseline as a lower bound / sanity check (search snippet only; arXiv ID not found). [appendix PDF](https://fanhongxing.github.io/Omni3DEdit/Omni3DEdit__A_Unified_3D_Editing_Benchmark_with_Region_Annotations_appendix.pdf)
- UMAS3D (2026): Pres-IoU on a 64^3 grid comparing surface occupancy of source and prediction inside a benchmark "Keep" region, plus Pres-PSNR/SSIM (search snippet only). [arXiv:2610.15533](https://arxiv.org/abs/2610.15533)
- Edit3D-Bench (dataset card): preservation of unedited regions via Chamfer Distance and masked PSNR/SSIM/LPIPS, overall quality via FID/FVD, condition alignment via DINO-I/CLIP-T (search snippet only). [Voxel51 card](https://docs.voxel51.com/dataset_zoo/datasets_hf/edit3d_bench.html)
- 3DEditVerse / "Towards Scalable and Consistent 3D Editing": 116,309 training and 1,500 test pairs; consistency = preservation of unedited regions (search snippet only). [arXiv:2510.02994](https://arxiv.org/abs/2510.02994)
- Earlier editing papers measured edit success only with CLIP: Vox-E (ICCV 2023) uses CLIP ViT-B/32 similarity and directional CLIP similarity between original and edited renders; no geometric locality metric. [arXiv:2303.12048](https://arxiv.org/abs/2303.12048)
- SKED (ICCV 2023): sketch-defined 3D edit region plus SDS; the sketch region gives an explicit locality prior (metrics not checked). [arXiv:2303.10735](https://arxiv.org/abs/2303.10735)
- Instruct-NeRF2NeRF (ICCV 2023): iterative dataset update with InstructPix2Pix; evaluation not checked in this session. [arXiv:2303.12789](https://arxiv.org/abs/2303.12789)

**Point cloud change detection (remote sensing)**
- M3C2 (Lague, Brodu, Leroux 2013, ISPRS J. Photogramm.) computes signed distance between two clouds along locally estimated normals within cylinders, with a confidence interval from local roughness (memory, unverified; not on arXiv, not fetched).
- Deep unsupervised ALS change detection (2023) benchmarks M3C2 and finds it performs poorly on airborne data partly because small ground-elevation shifts mark almost everything as changed, i.e. distance-threshold change detection is sensitive to global misregistration. [arXiv:2305.03529](https://arxiv.org/abs/2305.03529)
- Siamese KPConv follow-up (de Gélis et al., 2023) reports deep Siamese networks beating distance-based baselines including M3C2 for multiclass point cloud change detection. [arXiv:2304.12639](https://arxiv.org/abs/2304.12639)
- DC3DCD (de Gélis et al.): unsupervised deep-clustering multiclass 3D change detection. [arXiv:2305.05421](https://arxiv.org/abs/2305.05421)
- ISPRS Annals 2026 benchmark evaluates M3C2, C2C and KPConv-based classifiers with emphasis on zero-shot generalization. [ISPRS Annals XI-2-2026](https://isprs-annals.copernicus.org/articles/XI-2-2026/639/2026/isprs-annals-XI-2-2026-639-2026.pdf)

### Inferences
- Direct recipe for us: define the difference region D = symmetric difference of M_cf and M_canon (from part labels: the added/removed/shortened part, plus a margin). Score inside D only: (a) region F-score / coverage of M_cf points in D by the output (did the extra leg appear?), (b) output points in D that are absent from M_canon (no-op/canonical baseline must score low), (c) occupancy IoU in D on a voxel grid (like Pres-IoU). Report the M_canon-as-output and M_cf-as-output reference values, as the editing benchmarks do with source-copy baselines.
- For removed parts (armrest, bite), coverage-of-GT fails (nothing to cover); use "output occupancy inside the removed volume" (should be empty for M_cf-faithful outputs).
- Sensitivity: high, by construction, because the denominator is only the anomaly region rather than the whole object.
- Alignment: strong dependence. M3C2's failure under small global shifts warns that a region metric with a tight region and threshold will flag misalignment as change. Use our 24-pose + ICP alignment, maybe with ICP restricted to the shared (non-anomaly) region, and threshold relative to the GT diagonal.
- Fused outputs: region metrics are geometry-only, so fusion does not matter, which is their main advantage over counting.
- Cost: same as Chamfer on a subset; negligible.

### Gaps
- Omni3DEdit arXiv ID not found; EditHero metric definitions not verified in full text. The 2026 arXiv items (2610.*, 2604.*) are very recent and were read only through search summaries.
- M3C2 primary paper not fetched (journal, no arXiv).

## Q5. Property-specific checks (symmetry, length ratios, height profiles)

### Takeaway
No dedicated literature was retrieved in this session; these checks are straightforward to build from GT part labels and alignment, and are the natural metric for anomalies that change no count or topology (shortened leg).

### Cited Findings
- StructureNet encodes symmetry relations explicitly as graph edges, showing symmetry is a standard structural attribute in part-based shape models. [arXiv:1908.00575](https://arxiv.org/abs/1908.00575)

### Inferences
- Shortened leg: compare per-leg floor-contact height or the lowest point under each leg's footprint (requires alignment and leg localization from GT footprints in xz). A height profile (occupied area per horizontal slice) is a 1D signature that differs between M_cf and M_canon only in the slice band of the anomaly.
- Removed armrest / bite: reflective symmetry score across the object's mirror plane (e.g. Chamfer between output and its mirror) drops for M_cf; a canonicalized output stays symmetric. This is anomaly-agnostic but only works for anomalies that break a symmetry.

### Gaps
- Classic symmetry detection references (e.g. Mitra et al. 2006 "Partial and approximate symmetry detection") were not fetched; no arXiv link available (memory, unverified).

## Q6. Prior work on "did the 3D model follow the atypical input" / prior bias

### Takeaway
The key prior is Tatarchenko et al. (CVPR 2019): single-view 3D reconstruction networks behave like recognition/retrieval, statistically indistinguishable from classification and retrieval baselines, and the standard metrics/datasets hide this. No dedicated benchmark for atypical-structure fidelity in modern image-to-3D models was found; adjacent work exists on OOD shapes for text-to-3D and on shape priors.

### Cited Findings
- Tatarchenko, Richter, Ranftl, Li, Koltun, Brox, "What Do Single-view 3D Reconstruction Networks Learn?" (CVPR 2019): encoder-decoder single-view reconstruction methods are statistically indistinguishable from classification-based and retrieval-based baselines on ShapeNet; attributes this to dataset composition and evaluation protocols; also argues for F-score over Chamfer/IoU. [arXiv:1905.03678](https://arxiv.org/abs/1905.03678)
- "Beyond Prompts: Unconditional 3D Inversion for Out-of-Distribution Shapes" (2026): reports generation trajectories getting trapped in latent regions where prompt changes have little effect; evaluates on 200 DT4D characters plus 80 TRELLIS-generated shapes; text-conditioned, so adjacent (search snippet only). [arXiv:2604.14914](https://arxiv.org/abs/2604.14914)
- AutoSDF notes its learned shape prior favors categories with abundant CAD models (direct statement of prior bias, not an image-to-3D benchmark) (search snippet only). [arXiv:2203.09516](https://arxiv.org/abs/2203.09516)
- IC3D reports image-conditioned 3D diffusion can still condition on OOD images (search snippet only). [arXiv:2211.10865](https://arxiv.org/abs/2211.10865)

### Inferences
- Tatarchenko et al. is the closest conceptual precedent and supports pairing a global metric with an anomaly-specific one, and comparing against a "retrieval" reference (here M_canon as the retrieved typical shape).

### Gaps
- No benchmark found that measures counterfactual part-level fidelity (extra/missing/shortened part) for TripoSR/TRELLIS/Hunyuan3D. An "extended" search for this returned nothing direct, which is weak evidence the niche is open; a dedicated search on compositional generalization in 3D reconstruction (not run, budget) could still find something.

# Rendering-based (multi-view 2D) and learned/perceptual metrics for comparing 3D shapes

Scope: metrics that compare 3D shapes through rendered 2D views (silhouettes, depth, normals, RGB), through learned image or 3D features, or through human/VLM judgement, judged for one use case: telling whether an image-to-3D output (TripoSR, TRELLIS, Hunyuan3D) kept a small local anomaly (5th leg, removed armrest, short leg) or regressed to the canonical shape. We have GT M_cf and M_canon, which differ only in a small region, and the input camera (V view).

Citation note: links were checked through search results or arXiv abstract pages in this session unless marked "(from memory, not re-checked this session)". Those IDs are standard and I am confident in them, but the report writer should treat them as lower-verification. Light Field Descriptor (Chen et al. 2003) and classic distance-transform/chamfer matching are not on arXiv.

## 1. Silhouette / mask IoU across views (and boundary IoU, Dice, 2D chamfer/Hausdorff)

### Takeaway
Multi-view silhouette IoU is well established as a training loss (differentiable rendering), but as an evaluation metric single-view reconstruction work has mostly used 3D IoU, Chamfer and F-score, not multi-view 2D IoU. Whole-mask IoU is dominated by large interior regions, so on its own it is a poor detector of thin parts. Boundary-focused or region-restricted variants fix this, and those are the variants worth using.

### Cited Findings
- **Silhouette as supervision.** SoftRas (Liu et al., ICCV 2019) trains a mesh generator "only ... with multi-view silhouettes"; the silhouette gap is backpropagated through a soft rasterizer. Its *test* metric is still 3D IoU on 13 ShapeNet categories, with each object rendered from 24 views at 64x64 (mean IoU 0.6234 silhouette-supervised vs 0.6015 NMR) — [SoftRas, arXiv 1904.01786](https://arxiv.org/abs/1904.01786). So multi-view silhouettes appear in training, not as the reported score.
- Neural 3D Mesh Renderer (Kato et al. 2018) and Perspective Transformer Nets (Yan et al. 2016) also use silhouette losses for single-view reconstruction — [NMR, arXiv 1711.07566](https://arxiv.org/abs/1711.07566); [PTN, arXiv 1612.00814](https://arxiv.org/abs/1612.00814) (from memory, not re-checked this session). PyTorch3D offers differentiable silhouette rendering for the same purpose — [PyTorch3D, arXiv 2007.08501](https://arxiv.org/abs/2007.08501) (from memory).
- **Single-view recon evaluation critique.** Tatarchenko et al. show that single-view 3D reconstruction networks mostly do recognition/retrieval: a retrieval baseline beats state-of-the-art methods. They blame dataset and evaluation practice and recommend F-score at a distance threshold (e.g. 1% of side length) over IoU/Chamfer — [Tatarchenko et al., CVPR 2019, arXiv 1905.03678](https://arxiv.org/abs/1905.03678). This is the same "regress to category prototype" behaviour the project measures.
- **IoU is dominated by interiors.** Boundary IoU: "the number of interior pixels grows quadratically in object size and can far exceed the number of boundary pixels, which only grows linearly", so Mask IoU under-penalizes boundary errors on large objects. Boundary IoU computes IoU only over pixels within distance d of each contour, so it is sensitive to boundary quality on large objects without over-penalizing small ones — [Cheng, Girshick, Dollar, Berg, Kirillov, CVPR 2021, arXiv 2103.16562](https://arxiv.org/abs/2103.16562).
- **Thin structures.** clDice measures overlap between a mask and the other mask's morphological skeleton ("centerline Dice"). It targets tubular/thin structures (vessels, roads, neurons) and claims topology preservation up to homotopy equivalence for 2D/3D binary masks; there is a differentiable soft-clDice — [Shit, Paetzold et al., CVPR 2021, arXiv 2003.07311](https://arxiv.org/abs/2003.07311). Directly relevant to chair legs, which are thin and count-like.
- **Hausdorff on masks.** Hausdorff distance is the standard boundary-worst-case metric in medical segmentation; Karimi & Salcudean propose losses to reduce it — [arXiv 1904.10030](https://arxiv.org/abs/1904.10030) (from memory, not re-checked). Dice in segmentation: V-Net — [arXiv 1606.04797](https://arxiv.org/abs/1606.04797) (from memory).
- **2D chamfer / distance transform on edges** (Barrow 1977, Borgefors 1988 chamfer matching) is classic and not on arXiv; no source retrieved this session.

### Inferences
- **Size of the signal.** A chair leg seen from the V view at 512 px may cover roughly 1-3% of the object's silhouette pixels. A 5th leg that is fully present vs fully missing then moves whole-mask IoU by only about that much, which is the same order as ordinary reconstruction noise (e.g. a slightly thicker seat). This is the same narrow-band problem the project already has with whole-object PDR (CLAUDE.md: about 0.35 vs 0.64). Plain mask IoU will not separate the cases well. (Order-of-magnitude reasoning, not measured.)
- **Dice vs IoU.** They are monotone transforms of each other (Dice = 2IoU/(1+IoU)), so switching between them changes no ranking; neither fixes interior dominance.
- **Better 2D variants, in order of usefulness for this project:**
  1. **Anomaly-region restricted scores** (Section 6): compute coverage only inside the pixels where M_cf and M_canon silhouettes differ.
  2. **Boundary IoU** with d of a few pixels: legs are mostly "boundary" at render resolution, so their weight goes up.
  3. **Skeleton (clDice-style) recall** for leg count/presence: robust to leg thickness errors.
  4. **2D Hausdorff / distance-transform chamfer** on silhouettes: very sensitive to one missing protrusion (max error = leg length), but also to any outlier blob, so it needs the region restriction too.
- **View choice.** (a) The V view (input camera): the anomaly is visible by construction, but the model sees this view, so silhouette agreement there partly tests input reprojection, not 3D belief. (b) Views where the anomaly is visible but differ from the input (e.g. +-30-60 deg azimuth): these test whether the anomaly was lifted into 3D. (c) Canonical views (front/side/top): comparable across objects. Pick views where the difference mask D = sil(M_cf) XOR sil(M_canon) is non-empty and not occluded; drop views where |D| is below a pixel threshold. The project's existing O (hidden) condition is the case where the input view has empty D, which is exactly where 2D scoring in the input view says nothing.
- **Alignment.** Silhouettes need the output in the GT frame and scale. Image-to-3D outputs come in a canonical frame with unknown scale/pose, so the existing 24-pose + ICP alignment (docs/decisions.md) must run first. A residual misalignment of a few pixels can hurt boundary IoU and Hausdorff more than mask IoU.

### Gaps
- I found no paper that reports multi-view 2D silhouette IoU as the primary metric for single-image-to-3D on GSO/Objaverse; SoftRas-era work reports 3D IoU. Absence is not proof.
- No source quantifies how many pixels a thin part needs before 2D IoU detects it.

## 2. Light Field Distance / Light Field Descriptor

### Takeaway
LFD (Chen et al. 2003) compares silhouettes from many views (about 10 views on each of 10 dodecahedron-based camera sets in the original, from memory) encoded with Zernike moments and Fourier descriptors, minimised over rotations. It is used in shape-generation evaluation (IM-NET line, grid-implicit GANs, GET3D--), but it is silhouette-only and coarse, and SDF-StyleGAN explicitly says it ignores local geometry fidelity. Not suited to a 1-leg difference.

### Cited Findings
- IM-NET describes LFD as rendering a shape from many cameras and encoding each view with Zernike moments and Fourier descriptors, "widely adopted in computer graphics" though less common in vision; IM-NET used LFD-based evaluation — [Chen & Zhang, CVPR 2019, arXiv 1812.02822](https://arxiv.org/abs/1812.02822).
- Grid-based implicit GAN argues point-based distances "do not align well with visual similarity" and adopts LFD for COV/MMD — [Ibing, Lim, Kobbelt, arXiv 2107.10607](https://arxiv.org/abs/2107.10607).
- GET3D-- reports Chamfer and LFD together — [arXiv 2307.14918](https://arxiv.org/abs/2307.14918).
- **Critique:** "A smaller LFD between shape A and shape B does not mean that their visual similarity is better than that of shape A and another shape C with a larger LFD, as LFD is based on silhouette images without considering the fidelity of the local shape geometry." SDF-StyleGAN proposes shading-image FID instead — [Zheng, Liu, Wang, Tong, SGP/CGF 2022, arXiv 2206.12055](https://arxiv.org/abs/2206.12055). Search snippets also note LFD is non-differentiable and cannot feed FID directly because it is not a Euclidean feature space.
- A public LFD evaluation script (used in the GET3D pipeline) needs OpenGL / a virtual display on servers — [HoLa-BRep LFD README on Hugging Face](https://huggingface.co/spaces/YuXingyao/HoLa-BRep/blob/main/eval/lfd/evaluation_scripts/README.md).
- Original: D.-Y. Chen, X.-P. Tian, Y.-T. Shen, M. Ouhyoung, "On Visual Similarity Based 3D Model Retrieval", Computer Graphics Forum (Eurographics) 2003. Not on arXiv; cited as [CTSO03] in SDF-StyleGAN.

### Inferences
- LFD is rotation-invariant by design (min over camera-set rotations), which is not needed here (we know the pose) and can only hide differences.
- Zernike/Fourier descriptors at low order capture global silhouette shape; a thin extra leg changes high-frequency content, which is down-weighted. Expect LFD(output, M_cf) and LFD(output, M_canon) to be nearly equal.
- It is useful only as a "global plausibility" sanity metric, not an anomaly metric.

### Gaps
- **The user asked about 3DILG and LION.** I could not verify that 3DILG uses LFD. LION reports 1-NNA with CD/EMD ([arXiv 2210.06978](https://arxiv.org/abs/2210.06978)); from search snippets I did not see LFD in LION. Treat "LFD in 3DILG/LION" as unverified, leaning no for LION.
- Exact view count in Chen 2003 is from memory.

## 3. Depth/normal map errors and input-view consistency metrics in image-to-3D papers

### Takeaway
Image-to-3D papers report geometry metrics (Chamfer, F-score, volume IoU) plus novel-view render metrics (PSNR/SSIM/LPIPS, CLIP similarity) on GSO/OmniObject3D/Toys4K. Numbers vary widely across papers because of normalisation and alignment choices. Depth/normal errors from fixed views are simple and sensitive to local geometry, and region-restricted depth error is a strong candidate here.

### Cited Findings
- LRM reports PSNR, SSIM, LPIPS and CLIP-similarity on rendered novel views (e.g. PSNR 20.1, CLIP-sim 91.0 for the final model on unseen data) — [Hong et al., arXiv 2311.04400](https://arxiv.org/abs/2311.04400).
- CRM uses CD, F-score@0.05, PSNR, SSIM, LPIPS and CLIP-similarity on 30 random GSO shapes — [arXiv 2403.05034](https://arxiv.org/abs/2403.05034).
- InstantMesh on GSO is reported differently by different papers: SPAR3D gives CD 0.145, F@0.1 0.546, PSNR 17.2, LPIPS 0.150 — [SPAR3D, arXiv 2501.04689](https://arxiv.org/abs/2501.04689); DiMeR gives CD 0.045, F1 0.964, PSNR 18.51, LPIPS 0.150 with 32k points and rescale+align — [DiMeR, arXiv 2504.17670](https://arxiv.org/abs/2504.17670). Same model, 3x different CD, because the protocols differ.
- MeshFormer and Multi-View LRM also pair CD/F-score with PSNR/SSIM/LPIPS — [arXiv 2408.10198](https://arxiv.org/abs/2408.10198); [arXiv 2406.07648](https://arxiv.org/abs/2406.07648).
- TRELLIS-protocol follow-ups render 4 views per asset at 30 deg elevation on Toys4K (3,218 assets), compute CLIP score against the condition image, FD_DINOv2 between generated and GT renders, and ULIP/Uni3D for mesh geometry. A third-party table lists TRELLIS image-to-3D mesh output at CLIP 89.09, FD_DINOv2 171.44, ULIP 39.97, Uni3D 35.61 — [UniLat3D, arXiv 2509.25079](https://arxiv.org/abs/2509.25079); [TRELLIS, arXiv 2412.01506](https://arxiv.org/abs/2412.01506). (Original TRELLIS table not read directly this session.)
- Hunyuan3D 2.0 evaluates shapes with ULIP-I/Uni3D-I (point cloud to image similarity) plus a 300-case user study — [arXiv 2501.12202](https://arxiv.org/abs/2501.12202); Hunyuan3D 2.1/2.5 reuse ULIP and Uni3D and note the metrics "may not fully reflect model capabilities" — [2.1, arXiv 2506.15442](https://arxiv.org/abs/2506.15442); [2.5, arXiv 2506.16504](https://arxiv.org/abs/2506.16504).
- TripoSR reports CD and F-score on GSO and OmniObject3D — [arXiv 2403.02151](https://arxiv.org/abs/2403.02151) (from memory, not re-checked). SF3D — [arXiv 2408.00653](https://arxiv.org/abs/2408.00653) (from memory). Zero123 — [arXiv 2303.11328](https://arxiv.org/abs/2303.11328), One-2-3-45 — [arXiv 2306.16928](https://arxiv.org/abs/2306.16928), InstantMesh — [arXiv 2404.07191](https://arxiv.org/abs/2404.07191) (IDs from memory/search listing).

### Inferences
- **Input-view PSNR/LPIPS is the wrong test here.** The anomaly is visible in V, so a model can paint it back in texture or in the near-surface geometry seen from V without reconstructing it in 3D. Input-view agreement mostly measures reprojection fidelity. Use held-out views where the anomaly is visible.
- **Depth error restricted to the difference region** is attractive: render depth of output, M_cf, M_canon from k views; in pixels where depth(M_cf) and depth(M_canon) differ by more than a threshold, ask which one the output's depth is closer to. This is a per-pixel version of PDR. It picks up geometry the silhouette cannot see (e.g. a shortened leg in front of the seat, where the silhouette is unchanged).
- Normal-map error is sensitive to surface noise and tessellation and adds nothing specific for missing/extra parts; low priority.
- RGB metrics mix texture and geometry. For a geometry question, render untextured (shaded grey) or use silhouette/depth.

### Gaps
- No image-to-3D paper I found reports depth-map error restricted to a region.

## 4. Learned perceptual metrics on renders (LPIPS, CLIP, DINO/DINOv2, DreamSim, FID/KID)

### Takeaway
These are built for global perceptual or semantic similarity. CLIP is documented to be weak on counting, orientation and viewpoint. LPIPS is patch-level and does respond to local changes but also to any texture/shading change. DreamSim is tuned on layout/pose/semantics, not small parts. FID/KID are distribution metrics and need many samples. None is a reliable per-object detector of one extra leg. DINOv2 patch features in the anomaly region may be the most usable of them.

### Cited Findings
- **CLIP blind spots.** MMVP finds "CLIP-blind pairs" (CLIP cosine > 0.95, DINOv2 < 0.6). Failures fall into 9 patterns including orientation, counting and viewpoint; 7 of 9 persist in larger CLIP models — [Tong et al., "Eyes Wide Shut?", CVPR 2024, arXiv 2401.06209](https://arxiv.org/abs/2401.06209).
- CLIP counting weakness is also the motivation of "Teaching CLIP to Count to Ten" — [Paiss et al., arXiv 2302.12066](https://arxiv.org/abs/2302.12066) (from memory, not re-checked).
- **DreamSim** argues LPIPS-type metrics work at pixel/patch level and miss mid-level differences (layout, object pose); DreamSim is an ensemble of CLIP, DINO and OpenCLIP ViT-B/16, fine-tuned on NIGHTS human triplet judgements, and "focuses heavily on foreground objects" — [Fu et al., NeurIPS 2023, arXiv 2306.09344](https://arxiv.org/abs/2306.09344).
- LPIPS — [Zhang et al., CVPR 2018, arXiv 1801.03924](https://arxiv.org/abs/1801.03924); CLIP — [arXiv 2103.00020](https://arxiv.org/abs/2103.00020); DINO — [arXiv 2104.14294](https://arxiv.org/abs/2104.14294); DINOv2 — [arXiv 2304.07193](https://arxiv.org/abs/2304.07193); FID — [arXiv 1706.08500](https://arxiv.org/abs/1706.08500); KID — [arXiv 1801.01401](https://arxiv.org/abs/1801.01401) (IDs from memory, standard).
- SDF-StyleGAN uses shading-image FID over multi-view renders to judge generated-shape quality as a distribution — [arXiv 2206.12055](https://arxiv.org/abs/2206.12055).

### Inferences
- **CLIP/DreamSim** likely treat a 4-leg and 5-leg chair as near-identical ("a chair"), which is the opposite of what we need. They could even reward regression to the canonical shape, because M_canon is more typical.
- **LPIPS** responds to local patch differences, but whole-image LPIPS averages over all patches, so it has the same dilution as mask IoU. A per-pixel LPIPS map (LPIPS returns spatial maps) averaged inside the difference mask is possible, but it is unvalidated for geometry.
- **DINOv2 patch features** inside the difference region: compare output patch features with M_cf vs M_canon patch features at the same locations. This is a reasonable exploratory probe, but it adds a learned black box when a plain depth/silhouette check answers the same question.
- **FID/KID** need hundreds to thousands of images and compare sets, not pairs; no per-object score. Not suitable.

### Gaps
- No paper found that directly tests LPIPS/DINO/DreamSim sensitivity to adding or removing one thin part of an object.

## 5. Learned 3D features (FPD, ULIP/ULIP-2, Uni3D, OpenShape) and distributional metrics (MMD, COV, 1-NNA)

### Takeaway
These are either set-level (FPD, MMD, COV, 1-NNA) or global-embedding similarities trained for category/text alignment (ULIP, Uni3D, OpenShape). They are not suitable for scoring a paired, per-object, small local edit: set metrics give no per-object number, and global embeddings are trained to be invariant to exactly the within-category variation we care about.

### Cited Findings
- **FPD**: Shu et al. introduce "Fréchet point cloud distance", an extension of FID using PointNet classifier features — [tree-GAN, ICCV 2019, arXiv 1905.06292](https://arxiv.org/abs/1905.06292). A 2025 survey notes FPD has largely been replaced in recent studies — [3D Shape Generation: A Survey, arXiv 2506.22678](https://arxiv.org/abs/2506.22678).
- **MMD/COV** come from Achlioptas et al. — [arXiv 1707.02392](https://arxiv.org/abs/1707.02392) (ID from memory). **1-NNA** applied to point clouds by PointFlow — [arXiv 1906.12320](https://arxiv.org/abs/1906.12320) (ID from memory). LION says COV and MMD are potentially unreliable and prefers 1-NNA — [arXiv 2210.06978](https://arxiv.org/abs/2210.06978). Not-So-Optimal Transport notes COV is not robust and that 1-NNA and COV can contradict each other — [arXiv 2502.12456](https://arxiv.org/abs/2502.12456). Bastico et al. stress-test JSD/MMD/COV/1-NNA under noise and recommend dropping JSD — [arXiv 2511.05308](https://arxiv.org/abs/2511.05308).
- **ULIP-2** (Salesforce) — [arXiv 2305.08275](https://arxiv.org/abs/2305.08275); **OpenShape** aligns point-cloud, image and text embeddings — [arXiv 2305.10764](https://arxiv.org/abs/2305.10764); ULIP — [arXiv 2212.05171](https://arxiv.org/abs/2212.05171) and Uni3D — [arXiv 2310.06773](https://arxiv.org/abs/2310.06773) (IDs from memory).
- A third-party paper notes ULIP-2 and Uni3D need coloured point clouds, so they gave all meshes uniform white colour before scoring — [Dual Volume Packing, arXiv 2506.09980](https://arxiv.org/abs/2506.09980).

### Inferences (why unsuitable)
1. **No paired per-object score** for FPD/MMD/COV/1-NNA: they compare distributions.
2. **Invariance by training**: ULIP/Uni3D/OpenShape are contrastively aligned with CLIP image/text space, so they inherit CLIP's counting/part blind spots (Section 4) and are trained to map all chairs near "chair".
3. **Typicality bias**: an embedding similarity to the input image could prefer the canonical-looking output.
4. **Input-sampling noise**: point-cloud encoders take about 1-10k points; a thin leg gets few points, and resampling noise may exceed the leg's contribution.
5. Use, if at all, only as a global "is this still a chair" sanity check.

### Gaps
- No study found measuring ULIP/Uni3D sensitivity to part count.

## 6. Human / VLM perceptual shape similarity

### Takeaway
There is older crowdsourced work on 3D style similarity and mesh quality, and recent VLM-as-judge work (GPTEval3D, 3DGen-Bench). None targets "is part X present", but a VLM or human forced-choice question ("which of these two reference chairs does this output match?") is a natural validation for any automatic metric.

### Cited Findings
- Crowdsourced style similarity metric for 3D shapes — [Dev, Lau, Liu, arXiv 1512.08826](https://arxiv.org/abs/1512.08826).
- Perceptual full-reference 3D mesh quality distance via crowdsourcing and metric learning — [Yildiz et al. 2018 (PDF, not arXiv)](https://www.cl.cam.ac.uk/~aco41/Files/Yildiz2018_Article_AMachineLearningFrameworkForFu.pdf).
- DR-KFS: a differentiable visual similarity metric that renders multi-view images and compares HardNet features on probabilistic keypoint maps; proposed as a replacement for Chamfer/EMD to get "better structural fidelity"; evaluated with a perceptual study — [Jin, Patil, Xiong, Zhang, arXiv 1911.09204](https://arxiv.org/abs/1911.09204).
- GPT-4V as a pairwise judge with Elo, including a "geometry details" criterion; reported to align with human preference — [Wu et al., CVPR 2024, arXiv 2401.04092](https://arxiv.org/abs/2401.04092). 3DGen-Bench raises concerns that a closed-source judge may add bias — [arXiv 2503.21745](https://arxiv.org/abs/2503.21745).

### Inferences
- VLMs share CLIP-style counting weaknesses (MMVP above), so a VLM judge for "5 legs vs 4" needs its own validation on the GT pair (M_cf vs M_canon renders) before use.
- A small human 2AFC study on renders (output vs M_cf and M_canon from a view showing the anomaly) is the cleanest ground truth for validating any automatic metric.

### Gaps
- No human-study dataset found that is specific to presence/absence of small parts.

## 7. Region-restricted IoU, difference masks and normalisation (the multi-view silhouette IoU proposal)

### Takeaway
There is close prior art in 3D editing benchmarks, which split scores into "edited region" vs "kept region" with masked Chamfer, masked PSNR/SSIM/LPIPS and preservation IoU, and use a no-op baseline. The user's idea maps onto this directly. Recommended form: per view, build the difference mask between the M_cf and M_canon silhouettes (or depths), then score the output by **anomaly recall** (added-part pixels covered) and **false fill** (removed-part pixels filled), normalised against the same model's canonical-condition output and against the two GT references.

### Cited Findings
- Edit3D-Bench measures preservation of unedited regions with Chamfer Distance and masked PSNR/SSIM/LPIPS — [Edit3D-Bench dataset card](https://docs.voxel51.com/dataset_zoo/datasets_hf/edit3d_bench.html).
- UMAS3D reports Pres-IoU, Pres-PSNR, Pres-SSIM over a "Keep" mask across canonical views, separately from target quality — [arXiv 2610.15533](https://arxiv.org/abs/2610.15533) (from search snippet only; formulas not read).
- EditFlow3D: CD_keep on the preservation region plus PSNR/SSIM/LPIPS under projected preservation masks — [arXiv 2608.03179](https://arxiv.org/abs/2608.03179) (snippet only).
- EditHero scores edit region and unchanged region separately and includes a no-op baseline that edits nothing, to expose metrics that reward doing nothing — [arXiv 2610.02298](https://arxiv.org/abs/2610.02298) (snippet only).
- Boundary IoU's band restriction is the segmentation precedent for computing IoU only over a chosen pixel subset — [arXiv 2103.16562](https://arxiv.org/abs/2103.16562).

### Inferences: concrete proposal and evaluation
**Definitions (per view v, binary silhouettes S at the same camera, after 24-pose + ICP alignment):**
- A_v = S(M_cf) AND NOT S(M_canon): pixels present only with the anomaly (the 5th leg). For removal anomalies (one armrest removed), R_v = S(M_canon) AND NOT S(M_cf) is the region of the removed part.
- **Anomaly recall** = |S(out) AND A_v| / |A_v| (did the output draw the extra part?).
- **False fill** = |S(out) AND R_v| / |R_v| (did the output fill in a part that should be missing?).
- Optionally dilate A_v/R_v by a few pixels' tolerance, or erode them to ignore pixels that only differ by boundary aliasing.
- Aggregate over views with |A_v| above a minimum pixel count, weighted by |A_v|.
- This is a 2D analogue of the project's existing "violation recall@tau", so they should agree; that agreement is a good sanity check.

**Why it is better than whole-silhouette IoU:** it removes the 97%+ of pixels that both references share, so ordinary reconstruction error in the shared region drops out of the numerator and denominator.

**Remaining confounds and how to normalise:**
1. *Reconstruction blur / fattening*: a bloated output covers A_v by accident. Control: also report coverage of a "null" ring of the same area just outside S(M_cf) ∪ S(M_canon) (a false-positive rate), and report recall minus that rate. Thin-part recall is meaningful only if it beats the background fill rate.
2. *Model's own canonical behaviour*: run the model on the canonical input (control C already exists: canonical object at the V camera) and compute the same recall on A_v. Δ = recall(cf input) − recall(canon input) isolates evidence use from generic tendency. This mirrors EditHero's no-op baseline.
3. *Reference points*: report the score of M_cf itself (recall 1, fill 0 by construction) and of M_canon (recall 0, fill 1), matching how CLAUDE.md asks PDR to be quoted with reference points.
4. *Visibility*: in the O (hidden) condition the input view has empty A_v, so scoring must use other views; that is where the evidence-use contrast Δ_EU lives.
5. *Occlusion in the scoring view*: A_v as defined from silhouettes ignores anomalies in front of the body (e.g. a shortened leg seen in front of the seat). Use **depth-difference masks** (|depth(M_cf) − depth(M_canon)| > tau) instead of, or as well as, silhouette XOR. Shortened legs show up as a silhouette change only at the foot; the depth mask covers both.
6. *Alignment error*: misalignment of a few pixels can shift a thin leg off A_v. Either dilate A_v, use a distance-based score (fraction of A_v pixels within k px of S(out)), or align in 2D by small translation search per view.

**Number of views:** 2 is the minimum (input V plus one off-axis visible view). Since rendering is cheap, use about 8-24 views on a sphere and keep those with non-empty A_v; this also gives a natural visibility weighting.

**Cost:** silhouette/depth rendering with PyTorch3D or nvdiffrast is milliseconds per view on GPU; essentially free next to model inference. No learned components.

**Relation to Chamfer-based PDR:** this is largely the 2D projection of a region-restricted 3D test. A fully 3D equivalent (sample points on the M_cf-only part, measure fraction within tau of the output surface) is already what violation recall@tau does. The 2D version adds view-dependent occlusion handling and pixel-level interpretability, and it fits figures well. It does not obviously add information beyond the existing 3D recall; the main gains are (a) robustness to surface sampling density and (b) an easy-to-explain picture. This should be checked empirically on existing outputs before adopting it.

### Gaps
- No prior art found that uses a **difference mask between two GT references** (counterfactual vs canonical) to score a reconstruction; the editing benchmarks use edit/keep masks from the edit specification, which is the closest analogue. Formulas for UMAS3D/EditFlow3D/EditHero were seen only in search snippets.
- No published threshold for the minimum anomaly pixel count per view; it needs to be chosen and recorded in docs/decisions.md.
- Correlation of 2D anomaly recall with the existing 3D violation recall@0.02 is unknown until computed on existing outputs.

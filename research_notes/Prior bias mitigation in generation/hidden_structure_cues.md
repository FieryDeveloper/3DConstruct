# Recovering hidden (occluded) structure in image-to-3D without the ground-truth object

Scope: mitigation for the V/P/O counterfactual setup (5-leg chair, missing armrest, short leg) on TripoSR, TRELLIS, Hunyuan3D 2.x. Budget: training-free plus LoRA. Under O the image has no evidence of the anomaly, so any method either (a) brings in a legitimate extra cue, or (b) changes the output from "always the mode" to a calibrated distribution.

Verification legend. **[V]** = arXiv ID and title confirmed by a web search in this session (2026-11-25). **[M]** = ID and title from memory, not re-checked this session (the arXiv API returned HTTP 429); confirm before citing. Claims about mechanism come from the cited page or search summary unless marked as inference.

## 1. Extra-cue conditioning (text, multi-view, parts/layout, VLM-in-the-loop)

### Takeaway
The cheapest real lever for O is a second input that carries the hidden fact: a second photo (Hunyuan3D-2mv, TRELLIS multi-image), an explicit part/box layout (OmniPart, Hunyuan3D-Omni bounding box, PartCrafter part count), or a text hint. Text alone is weak: TRELLIS's own text models are documented as worse than its image models, and 2D diffusion models are documented to fail at counts, so "a chair with five legs" is unlikely to work without layout or count guidance.

### Cited Findings
**Text + image**
- TRELLIS ships separate text-conditioned models (text-base 342M, text-large 1.1B, text-xlarge 2.0B); the README says "Text-conditioned models are less creative and detailed due to data limitations" and recommends generating an image with a text-to-image model first, then using TRELLIS-image. No joint text+image mode is described. — [TRELLIS repo](https://github.com/microsoft/TRELLIS); paper [M] [arXiv:2412.01506](https://arxiv.org/abs/2412.01506)
- Implication for a text hint: route it through a 2D model (text-guided image edit showing the 5th leg) and then image-to-3D. Counting is a known failure of text-to-image diffusion: "Make It Count" (test-time optimization, counts checkable at intermediate denoising steps) [V] [arXiv:2406.10210](https://arxiv.org/abs/2406.10210); "Counting Guidance" (training-free guidance from a counting network) [V] [arXiv:2306.17567](https://arxiv.org/abs/2306.17567); "Text-to-Image Diffusion Models Cannot Count, and Prompt Refinement Cannot Help" (T2ICountBench) [V] [arXiv:2503.06884](https://arxiv.org/abs/2503.06884).
- Magic123 combines 2D and 3D priors for image-to-3D (optimization based, slow, not native to TRELLIS/Hunyuan). — [M] [arXiv:2306.17843](https://arxiv.org/abs/2306.17843)
- SDFusion: multimodal 3D shape completion/generation conditioned on partial shape, image and text jointly, with per-modality weighting. Training required; a template for "partial observation + text hint" conditioning. — [M] [arXiv:2212.04493](https://arxiv.org/abs/2212.04493)

**Multi-image / sparse view**
- Hunyuan3D-2mv is "finetuned from Hunyuan3D-2 to support multiview controlled shape generation"; input is a dict of front/left/back images. Training-free to use (released weights). — [Hunyuan3D-2mv model card](https://huggingface.co/tencent/Hunyuan3D-2mv); parent report [V] [arXiv:2501.12202](https://arxiv.org/abs/2501.12202)
- TRELLIS multi-image conditioning: README says it "is based on tuning-free algorithm without training a specialized model". The mode names ("stochastic" / "multidiffusion") I recalled are NOT stated in the README text I fetched; they may be in the code (`pipeline.run_multi_image(..., mode=...)`), unverified. — [TRELLIS repo](https://github.com/microsoft/TRELLIS)
- Feed-forward multi-view LRMs exist (e.g. InstantMesh [M] [arXiv:2404.07191](https://arxiv.org/abs/2404.07191)); TripoSR itself is single-image only [M] [arXiv:2403.02151](https://arxiv.org/abs/2403.02151).

**Part count / layout conditioning**
- OmniPart: autoregressive planner outputs a sequence of 3D part bounding boxes (guided by 2D part masks), then a TRELLIS-based rectified-flow stage synthesizes parts. Editing the box list (add a 5th leg box, delete an armrest box, shorten a leg box) is a direct layout lever on a TRELLIS backbone. Training was done by the authors; use is training-free. — [V] [arXiv:2507.06165](https://arxiv.org/abs/2507.06165)
- PartCrafter: compositional latent DiT denoising several parts jointly from one image, no segmentation input; claims to generate parts not visible in the image. Number of parts is an input (per memory of the paper; confirm). — [V] [arXiv:2506.05573](https://arxiv.org/abs/2506.05573)
- BANG: "generative exploded dynamics" splits an asset into parts; part-level editing. — [V] [arXiv:2507.21493](https://arxiv.org/abs/2507.21493)
- Hunyuan3D-Omni (on Hunyuan3D 2.1): extra controls via point cloud, voxel, bounding box (8x3 corners, controls aspect/dimensions), skeleton; all encoded as point clouds by a shallow encoder. Point cloud control "can handle partial or noisy input". A partial point cloud or coarse voxel containing the 5th leg is a legitimate hidden-structure cue if it comes from a non-GT source (e.g. depth sensor, a VLM-placed primitive). — [V] [arXiv:2509.21245](https://arxiv.org/abs/2509.21245)
- PartPacker (part-level generation, single image) [M] [arXiv:2506.09980](https://arxiv.org/abs/2506.09980); PartGen (multi-view part segmentation + part completion; "can hallucinate entirely invisible parts") [V] [arXiv:2412.18608](https://arxiv.org/abs/2412.18608).
- Layout planning by LLM: LayoutGPT [M] [arXiv:2305.15393](https://arxiv.org/abs/2305.15393).

**VLM in the loop**
- "Let Language Constrain Geometry" (VLM3D): VLM answers yes/no about the 3D sample; log-odds turned into a differentiable reward that steers the iterative sampling of native 3D models to fix spatial errors. Training-free guidance; closest to "check leg count, steer". — [V] [arXiv:2511.14271](https://arxiv.org/abs/2511.14271)
- Different VLM3D for SDS text-to-3D with VLM-informed prompts. — [V] [arXiv:2509.15772](https://arxiv.org/abs/2509.15772)
- Render-critique-correct loops in CAD/code generation: CADCodeVerify [V] [arXiv:2410.05340](https://arxiv.org/abs/2410.05340); a 2026 study reports VLM feedback keeps refinement productive past round 1 while analytic feedback saturates [V, not read in full] [arXiv:2607.05573](https://arxiv.org/abs/2607.05573); SceneAssistant prunes low-quality assets via VLM visual feedback [V] [arXiv:2603.12238](https://arxiv.org/abs/2603.12238).
- GPTEval3D: GPT-4V as a pairwise judge of 3D generations [M] [arXiv:2401.04092](https://arxiv.org/abs/2401.04092).

### Inferences
- For O the only honest extra cues are: another view, a context cue in the same image (shadow, reflection, a leg tip peeking at the occlusion boundary, which is really P), a user/text statement, or a prior over the category. Text and layout cues test "can the model follow an instruction about hidden structure", not "can it infer it". Report them as a separate condition (e.g. O+hint) so PDR(O) stays a pure evidence-use measure.
- Practical ranking for this repo: (1) Hunyuan3D-2mv with an extra rendered view: zero training, clean ablation (how many views until the anomaly appears). (2) OmniPart / Hunyuan3D-Omni box edits as a "layout hint" condition on TRELLIS / Hunyuan. (3) Text-edited 2D image then image-to-3D. (4) VLM3D-style guidance. TripoSR has no extra-input path; only post-hoc or multi-seed options apply.
- A LoRA could teach TRELLIS/Hunyuan a joint "image + count token" input, but that needs paired data with counts; PartNet part labels could supply it (not tested anywhere I found).

### Gaps
- No paper found that tests joint image+text conditioning on TRELLIS or Hunyuan3D for count/part changes on hidden sides.
- Whether PartCrafter/OmniPart follow a box list that contradicts the image (5 legs where image shows 4) is untested in what I read.
- TRELLIS multi-image mode names not confirmed from README.

## 2. Amodal completion (2D and 3D) and whether it adds or removes prior filling

### Takeaway
Amodal methods are built to fill hidden regions with the most plausible (typical) completion, so under O they will increase prior filling, not reduce it. They help the P condition (partially occluded anomaly) by keeping the visible evidence of the anomaly while completing the rest, and some generate multiple samples, which is useful for calibrated O behaviour.

### Cited Findings
- pix2gestalt: diffusion model fine-tuned to synthesize the whole object behind an occluder (amodal segmentation by synthesis); output can feed image-to-3D. — [V] [arXiv:2401.14398](https://arxiv.org/abs/2401.14398)
- Amodal3R (ICCV 2025): built on TRELLIS, adds occlusion-mask conditioning via mask-weighted multi-head cross-attention and an occlusion-aware attention layer; argues 2D-complete-then-3D pipelines give view-inconsistent completions; beats two-stage baselines on Replica and real images; trained only on synthetic data. Directly applicable to TRELLIS (released weights). — [V] [arXiv:2503.13439](https://arxiv.org/abs/2503.13439), [ICCV page](https://openaccess.thecvf.com/content/ICCV2025/html/Wu_Amodal3R_Amodal_3D_Reconstruction_from_Occluded_2D_Images_ICCV_2025_paper.html)
- DeOcc-1-to-3: 3D de-occlusion from a single image via self-supervised multi-view diffusion. — [V] [arXiv:2506.21544](https://arxiv.org/abs/2506.21544)
- Gen3DSR (3DV 2025): single-image scene reconstruction; detect objects, amodal-complete each, reconstruct each with an object-level model, place by unprojected depth. Modular, training-free composition. — [V] [arXiv:2404.03421](https://arxiv.org/abs/2404.03421)
- SAM 3D Objects (Meta, Nov 2025): single image to geometry, texture and layout; project page says reconstructions are "robust to occlusion in the input image". A third-party lab benchmark found occluded regions "plausible but not exact", tending toward symmetric shapes. — [V] [arXiv:2511.16624](https://arxiv.org/abs/2511.16624), [Meta page](https://ai.meta.com/sam3d/); third-party [V, not read in full] [arXiv:2608.26383](https://arxiv.org/abs/2608.26383)
- HoloPart (ICLR 2026): 3D part amodal segmentation; completes incomplete part segments into full parts with a diffusion model (local + global shape attention); benchmarks on ABO and PartObjaverse-Tiny. — [V] [arXiv:2504.07943](https://arxiv.org/abs/2504.07943)
- Other amodal / multi-object: Progressive mixed-context amodal completion [M] [arXiv:2312.15540](https://arxiv.org/abs/2312.15540); Amodal Depth Anything [M] [arXiv:2412.02336](https://arxiv.org/abs/2412.02336); MIDI multi-instance diffusion for scenes [M] [arXiv:2412.03558](https://arxiv.org/abs/2412.03558); CAST scene reconstruction with occlusion-aware generation [M] [arXiv:2502.12894](https://arxiv.org/abs/2502.12894).

### Inferences
- SAM 3D's "plausible but symmetric" occluded completions are the same prior-filling behaviour we measure. These models are good "strong prior" baselines for O and good "evidence-preserving" methods for P.
- Amodal3R is the natural test of whether mask-aware conditioning helps P (anomaly cut by the occluder) on a TRELLIS backbone. Under O it should look like TRELLIS.

### Gaps
- I found no paper measuring whether amodal completion preserves atypical structure (counterfactual parts) versus regressing to typical shape. This is a gap our benchmark fills.

## 3. Calibrated uncertainty and diversity in occluded regions

### Takeaway
A defensible target for O is "the output distribution covers the anomaly with non-trivial probability and is diverse exactly where the image is uninformative", not "always the mode". Established metrics exist: TMD (diversity) with UHD (fidelity to the observed part) from multimodal shape completion, best-of-N (oracle) accuracy from probabilistic single-view work, and MMD/COV/1-NNA for distribution match.

### Cited Findings
- Multimodal Shape Completion via cGANs (ECCV 2020): defines TMD (total mutual difference among k completions, diversity) and UHD (unidirectional Hausdorff from partial input to completion, fidelity); code includes eval scripts. — [V] [arXiv:2003.07717](https://arxiv.org/abs/2003.07717), [code](https://github.com/ChrisWu1997/Multimodal-Shape-Completion)
- Follow-ups reporting TMD/UHD/MMD: IMLE shape completion [V] [arXiv:2106.16237](https://arxiv.org/abs/2106.16237); ImAM [V] [arXiv:2303.14700](https://arxiv.org/abs/2303.14700); Argus3D [V] [arXiv:2402.12225](https://arxiv.org/abs/2402.12225); AutoSDF (multimodal completion, reconstruction) [V] [arXiv:2203.09516](https://arxiv.org/abs/2203.09516).
- Viewset Diffusion (ICCV 2023): frames single-view reconstruction as ambiguous ("not to recover the exact shape ... of the invisible regions but to generate a plausible reconstruction"); builds an ambiguous benchmark; reports that sampling several reconstructions raises best-sample PSNR. — [V] [arXiv:2306.07881](https://arxiv.org/abs/2306.07881)
- DiffHuman: probabilistic single-image human reconstruction, diverse in unseen parts. — [V] [arXiv:2404.00485](https://arxiv.org/abs/2404.00485)
- arXiv:2405.11914 models a 3D shape distribution from an ambiguous single image and samples multiple hypotheses. — [V, title not confirmed] [arXiv:2405.11914](https://arxiv.org/abs/2405.11914)
- RIGI: uncertainty from disagreement of two jointly optimized Gaussian models, larger in unobserved views; used to reweight losses. — [V] [arXiv:2411.18866](https://arxiv.org/abs/2411.18866)
- UAR-Scenes (ICCV 2025): per-pixel uncertainty to select trusted pseudo-views for unseen/occluded regions. — [V] [arXiv:2503.15742](https://arxiv.org/abs/2503.15742)
- Bayes' Rays (post-hoc uncertainty for NeRFs) [M] [arXiv:2309.03185](https://arxiv.org/abs/2309.03185); FisherRF [M] [arXiv:2311.17874](https://arxiv.org/abs/2311.17874); PixelNeRF [M] [arXiv:2012.02190](https://arxiv.org/abs/2012.02190); MCC [M] [arXiv:2301.08247](https://arxiv.org/abs/2301.08247); Diffusion with Forward Models (samples consistent with partial observation) [M] [arXiv:2306.11719](https://arxiv.org/abs/2306.11719); PVD (multimodal completion by point-voxel diffusion) [M] [arXiv:2104.03670](https://arxiv.org/abs/2104.03670); PointFlow (MMD/COV/1-NNA) [M] [arXiv:1906.12320](https://arxiv.org/abs/1906.12320).

### Inferences
- Training-free recipe for TRELLIS/Hunyuan/TripoSR (TripoSR is deterministic, so only TRELLIS/Hunyuan apply): draw N seeds per object, measure (a) per-region variance (voxel occupancy entropy across seeds, split into visible vs hidden by the existing visibility code), (b) anomaly coverage = fraction of seeds with the anomaly (e.g. leg count from PartNet-style part detection), (c) fidelity on visible region (UHD-like: distance from visible GT surface to output). A calibrated model has higher hidden-region variance than visible-region variance, and near-zero anomaly coverage under O is "prior-consistent" not "wrong".
- Raising sampling temperature, lowering CFG scale, or reducing guidance on hidden regions are training-free knobs to trade mode-collapse for diversity; I found no paper testing these specifically on TRELLIS/Hunyuan.

### Gaps
- No paper found that studies seed diversity of TRELLIS/Hunyuan3D in occluded regions or reports TMD-style metrics for modern image-to-3D models. Matisse (training-free uncertainty for a 3D generative model) surfaced in search with ID arXiv:2609.38746 but the search tool flagged the ID as odd; unverified.

## 4. Shadows, reflections, physics as evidence for hidden geometry

### Takeaway
Shadows can constrain unseen shape: "Shadows Shed Light on 3D Objects" recovers multiple 3D shapes consistent with a cast shadow via differentiable rendering. This is a legitimate O cue (render the counterfactual object with a light so the 5th leg's shadow is visible), but no feed-forward image-to-3D model is known to use it.

### Cited Findings
- Shadows Shed Light on 3D Objects (CVPR 2023 as "What You Can Reconstruct From a Shadow"): differentiable image formation jointly infers shape, pose and light from the shadow of an occluded object; works with unknown light and pose; yields multiple solutions consistent with the shadow. — [V] [arXiv:2206.08990](https://arxiv.org/abs/2206.08990)
- "Shadows Don't Lie and Lines Can't Bend!" (generated images lack physically consistent shadows/geometry) — [M] [arXiv:2311.17138](https://arxiv.org/abs/2311.17138)

### Inferences
- A clean experiment: an O+shadow condition (anomaly hidden from camera, but its shadow on the floor visible). If PDR rises vs O, the model uses indirect evidence. If not, a shadow-consistency term in a training-free guidance loop (render shadow of candidate, compare) is a possible mitigation. This is speculative; no source tests it.

### Gaps
- No paper found using reflections or shadows as conditioning for TRELLIS/Hunyuan/TripoSR.

## 5. Interactive / iterative: generate, inspect hidden side, correct, regenerate

### Takeaway
TRELLIS-native training-free editing (VoxHammer; TRELLIS's own variant/local editing; Nano3D) gives a concrete correct-and-regenerate loop: render the hidden side, a user or VLM marks the region, edit the latent in a 3D mask while preserving the rest.

### Cited Findings
- VoxHammer (3DV 2026): training-free 3D editing on TRELLIS latents via 3D inversion, then denoising with cached latents and KV tokens swapped in for preserved regions; introduces Edit3D-Bench (100 models with 3D masks); user study favoured it over Instant3DiT and TRELLIS; text alignment weaker, fidelity capped by TRELLIS resolution (secondary summaries). — [V] [arXiv:2508.19247](https://arxiv.org/abs/2508.19247), [project page](https://huanngzh.github.io/VoxHammer-Page)
- TRELLIS README lists "generating variants of the same object or local editing of the 3D asset" and an `example_variant.py`. — [TRELLIS repo](https://github.com/microsoft/TRELLIS)
- Nano3D: training-free 3D editing without masks (ICLR 2026). ID likely arXiv:2510.15019 (seen in search, not opened). — [ICLR page](https://iclr.cc/virtual/2026/poster/10007854); [unverified ID] [arXiv:2510.15019](https://arxiv.org/abs/2510.15019)
- Easy3E: feed-forward 3D asset editing via rectified voxel flow. — [V] [arXiv:2602.21499](https://arxiv.org/abs/2602.21499)
- NeRFiller: 3D inpainting by iterative 2D diffusion inpainting [M] [arXiv:2312.04560](https://arxiv.org/abs/2312.04560).
- VLM-as-critic steering of native 3D sampling: see VLM3D [V] [arXiv:2511.14271](https://arxiv.org/abs/2511.14271).

### Inferences
- Loop for O: TRELLIS output, render from the hidden side, VLM asked "how many legs / is there a left armrest" against a text statement of the intended object, if mismatch then VoxHammer edit within a box mask. Without a text statement of the anomaly, a VLM has nothing to check against under O, so this loop is a "hint-following" mitigation, not evidence inference.

### Gaps
- No published loop combining VLM critique with VoxHammer-style editing on TRELLIS found.

## 6. Evaluating O-condition outputs as "reasonable" without seeing the anomaly

### Takeaway
Score O outputs against what the input supports: (1) fidelity to the visible part (UHD / visible-region Chamfer), (2) plausibility under the category prior (distance to M_canon, or to a set of real category shapes via MMD/COV), (3) diversity in the hidden region (TMD, per-region seed variance), and (4) coverage: is the true counterfactual within the sample set (best-of-N, as in Viewset Diffusion).

### Cited Findings
- Fidelity/diversity pair TMD + UHD — [V] [arXiv:2003.07717](https://arxiv.org/abs/2003.07717)
- Best-of-N sample metric under ambiguity — [V] [arXiv:2306.07881](https://arxiv.org/abs/2306.07881)
- Distribution metrics MMD/COV/1-NNA — [M] PointFlow [arXiv:1906.12320](https://arxiv.org/abs/1906.12320)
- VLM-judge evaluation of 3D outputs — [M] GPTEval3D [arXiv:2401.04092](https://arxiv.org/abs/2401.04092)

### Inferences
- In repo terms: under O, M_canon-like output (PDR about 0.64 vs M_canon reference) is the expected, reasonable answer; the failure to flag is low visible-region fidelity or collapse of hidden-region diversity to zero. Report "anomaly coverage over N seeds" next to PDR(O).

### Gaps
- No standard metric found for "calibration" of 3D generative samples (e.g. predicted part-count probabilities vs actual frequency in data).

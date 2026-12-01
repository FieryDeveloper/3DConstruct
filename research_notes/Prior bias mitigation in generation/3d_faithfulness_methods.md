# Methods to make image-to-3D generation follow the input over learned shape priors

Scope: training-free inference methods and light fine-tuning for TripoSR (deterministic LRM), TRELLIS (two-stage rectified flow: sparse structure (SS) then structured latent (SLAT)), Hunyuan3D 2.x (flow-matching DiT on ShapeVAE latents). No method may see the GT 3D object.

How this was checked (session of 2026-11-25): every arXiv ID below was resolved on arxiv.org/abs and the title (and date) matched; the abstract was read for every paper marked [abs]. Papers marked [title] had only their title and date confirmed. Code availability, reported numbers beyond the abstract, and venue were NOT checked unless stated; treat "code" columns as unverified. Items labelled "Inference" are my reasoning, not paper claims.

## 1. Measurement / reconstruction guidance during 3D diffusion or flow sampling

### Takeaway
There is a direct, recent precedent for exactly our I2 idea: a training-free observation-likelihood guidance on a pretrained image-to-3D model's occupancy (on SAM 3D, which is TRELLIS-like), plus several training-free guidance/inversion methods built on TRELLIS's SS and SLAT flows (SpaceControl, GuideFlow3D, VoxHammer, Nano3D, InpaintSLat, VS3D). Generic flow-model posterior samplers (FlowDPS, FlowChef, Universal Guidance) give the update rules. None of these targets "regression to the typical shape" specifically.

### Cited Findings
- **Guiding Image-to-3D Generation with Test-Time Partial Observations** (Sep 2026) [abs]: training-free; guides a pretrained image-to-3D model with a "ray-consistent observation likelihood defined over the model's occupancy representation, combining surface occupancy and free-space evidence"; applied to SAM 3D and its multi-view extension; reports substantially improved geometric fidelity across observability levels and also visual quality. Closest prior work to I2. Needs partial geometric observations (e.g. depth); a monocular depth estimate is a possible substitute (inference, untested by the paper as far as the abstract says). — [arXiv 2609.10531](https://arxiv.org/abs/2609.10531)
- **SpaceControl** (Dec 2025) [abs]: training-free test-time spatial control; encodes user geometry (primitives to meshes) into the latent space as guidance; a control parameter trades geometric fidelity against realism; reported to beat training-based and optimization-based baselines in geometric faithfulness; works with modern generators (search snippet says TRELLIS). Fit: TRELLIS SS stage; a coarse voxel from a visual-hull of the input silhouette could be the control (inference). — [arXiv 2512.05343](https://arxiv.org/abs/2512.05343)
- **GuideFlow3D** (Oct 2025) [abs]: training-free, "inspired by universal guidance"; periodically adds a differentiable-loss guidance step to a pretrained rectified-flow 3D model (TRELLIS SLAT per search snippet) during sampling; used for appearance transfer with part-aware and self-similarity losses. Template for adding a render loss to TRELLIS sampling. — [arXiv 2510.16136](https://arxiv.org/abs/2510.16136)
- **InpaintSLat** (May 2026) [abs]: training-free; observes that in structured 3D latent diffusion "the underlying geometric structure is established during the early stages of the diffusion process and exhibits high sensitivity to the initial noise"; optimizes the initial noise via a rectified-flow backprop approximation with spectral parameterization. Directly relevant to where structure forms in TRELLIS SS and to I1 timing. — [arXiv 2605.00664](https://arxiv.org/abs/2605.00664)
- **VoxHammer** (Aug 2025) [abs]: training-free 3D editing in TRELLIS latent space: inverts a 3D model, caches inverted latents and key/value tokens per timestep, then replaces features of preserved regions during denoising. Gives a working 3D inversion for TRELLIS. — [arXiv 2508.19247](https://arxiv.org/abs/2508.19247)
- **Nano3D** (Oct 2025) [abs]: training-free; integrates FlowEdit into TRELLIS guided by front-view renderings, with Voxel/Slat-Merge; built a 100k editing-pair dataset (Nano3D-Edit-100k). A source of counterfactual pairs for I3 (inference). — [arXiv 2510.15019](https://arxiv.org/abs/2510.15019)
- **Easy3E** (Feb 2026) [abs]: feed-forward TRELLIS-based editing from a single edited view via "Voxel FlowEdit" in the sparse voxel latent space. — [arXiv 2602.21499](https://arxiv.org/abs/2602.21499)
- **VS3D, Velocity-Space 3D Asset Editing** (May 2026) [abs]: inversion-free, training-free, mask-free; derives edit/preserve signals by contrasting the frozen model's source- vs target-conditioned velocities; per-step asset-specific anchor replaces the unconditional embedding; code stated public. Relevant to I1 (contrast of conditioned velocities is a form of negative guidance). Search snippet says it targets TRELLIS 2.0 (not verified in abstract). — [arXiv 2605.07385](https://arxiv.org/abs/2605.07385)
- **DPS** (2022) [title]: posterior sampling by adding the measurement-loss gradient on the Tweedie x0 estimate. — [arXiv 2209.14687](https://arxiv.org/abs/2209.14687)
- **FlowDPS** (Mar 2025) [abs]: extends diffusion inverse solvers to flow matching by a flow-version of Tweedie's formula, splitting the flow ODE into clean-image and noise components. Directly applicable update rule for TRELLIS and Hunyuan3D (both rectified flow). — [arXiv 2503.08136](https://arxiv.org/abs/2503.08136)
- **FlowChef** (Nov 2024) [abs]: steers rectified-flow models in the vector field for controlled generation and inverse problems, avoiding backprop through the ODE solver and inversion. Cheaper alternative to DPS-style gradients. — [arXiv 2412.00100](https://arxiv.org/abs/2412.00100)
- **Universal Guidance** (Feb 2023) [abs]: arbitrary differentiable guidance functions on a pretrained diffusion model without retraining. — [arXiv 2302.07121](https://arxiv.org/abs/2302.07121)
- **Light Transport-aware DPS (PDPS)** (Jan 2025) [abs]: DPS on a latent 3D (monoplanar) diffusion prior with gradients from a differentiable volume renderer; single-view reconstruction of clouds. Proof that render-loss DPS in a 3D latent works, though in a narrow domain. — [arXiv 2501.05226](https://arxiv.org/abs/2501.05226)
- **Predicting 3D structure by latent posterior sampling** (May 2026 arXiv) [abs]: diffusion prior over 3D latents plus a volumetric-rendering likelihood; posterior samples from single-view, noisy, sparse-pixel, sparse-depth observations. — [arXiv 2605.10830](https://arxiv.org/abs/2605.10830)
- **Robust Inverse Graphics (RIG)** (Feb 2024) [abs]: Bayesian posterior inference over a NeRF scene prior and a corruption NeRF from a single image. — [arXiv 2402.01915](https://arxiv.org/abs/2402.01915)
- **Adaptive 3D reconstruction via diffusion priors and forward curvature-matching likelihood updates** (Nov 2025) [abs]: replaces heuristic fixed step sizes of DPS-style likelihood updates with a curvature-matched step for point-cloud reconstruction. Relevant to step-size tuning for I2. — [arXiv 2511.06310](https://arxiv.org/abs/2511.06310)
- **Hunyuan3D-Omni** (Sep 2025) [abs]: built on Hunyuan3D 2.1, adds point-cloud, voxel, bounding-box and skeleton conditioning; reports improved generation accuracy. A trained (not training-free) route to feed extra evidence (e.g. a monocular-depth point cloud) to the Hunyuan family. — [arXiv 2509.21245](https://arxiv.org/abs/2509.21245)

### Inferences
- For TRELLIS, I2 is best placed in the SS flow (the 64^3 occupancy stage), because InpaintSLat reports structure is fixed early and the observation-likelihood paper guides occupancy. A silhouette/visual-hull free-space term ("voxels that project outside the mask must be empty") is cheap and needs no renderer gradient through SLAT.
- For Hunyuan3D, guidance requires decoding the ShapeVAE latent to an SDF and rendering a silhouette/depth; FlowDPS gives the x0 formula. Cost scales with decoder resolution.
- For TripoSR (deterministic, no sampling), sampling-time guidance does not apply; only post-hoc refinement (section 2) or fine-tuning (section 3) do.

### Gaps
- No paper found that applies DPS-style silhouette/depth guidance to Hunyuan3D 2.x specifically.
- Quantitative gains of SpaceControl, GuideFlow3D and the partial-observation paper were not read (abstract only).
- Whether the partial-observation guidance code is released: not checked.

## 2. Test-time optimization, refinement, best-of-N and inference-time scaling

### Takeaway
Two families: (a) post-hoc geometry refinement against input-view cues (REFINE, RGBD-to-3D depth matching, SDS pipelines like Magic123/DreamCraft3D, generation-reconstruction cycles like Cycle3D/IM-3D/Ouroboros3D/3D-Adapter), and (b) noise search with a verifier (ITS3D on TRELLIS, TRIM, InpaintSLat noise optimization). For image-to-3D, verifiers are noted to be hard to build; an input-view reprojection score (silhouette IoU / depth agreement) is a natural verifier that does not need GT 3D (inference).

### Cited Findings
- **REFINE** (2021) [abs]: argues single-view methods follow a "nearest-neighbor" strategy, showing inconsistencies between reconstructions and input images and poor cross-domain generalization; proposes a black-box test-time mesh refinement step for any method, optimized per instance at test time. — [arXiv 2108.09911](https://arxiv.org/abs/2108.09911)
- **RGBD-to-3D Object Mesh Refinement via Depth Matching and Symmetry Propagation** (Oct 2026) [abs]: training-free, closed-form, plug-and-play; corrects the visible surface by bipartite matching to back-projected depth points, mirrors corrections across a detected symmetry plane, propagates with a smoothness solver; "orders of magnitude faster" than optimization-heavy refinement; consistent gains on GSO and OmniObject3D with five backbones. Note: symmetry propagation would actively harm asymmetric anomalies (one armrest removed) (inference). Needs a depth map; MoGe/Depth Anything could supply it. — [arXiv 2610.11187](https://arxiv.org/abs/2610.11187); depth estimators: [MoGe 2410.19115](https://arxiv.org/abs/2410.19115), [Depth Anything V2 2406.09414](https://arxiv.org/abs/2406.09414) [title]
- **MeTTA** (Aug 2024) [abs]: test-time adaptation of geometry, appearance and pose for out-of-distribution single images using a generative prior. — [arXiv 2408.11465](https://arxiv.org/abs/2408.11465)
- **Magic123** (Jun 2023) [abs]: two-stage NeRF then mesh optimization with reference-view supervision plus 2D and 3D diffusion priors; a single trade-off parameter between 2D (imaginative) and 3D (precise) priors. Per-object optimization, slow (minutes to hour scale; exact time not checked). The 3D prior (Zero-1-to-3) is itself a shape prior, so the trade-off knob is relevant to our question. — [arXiv 2306.17843](https://arxiv.org/abs/2306.17843)
- **DreamCraft3D** (Oct 2023) [abs]: reference-image-guided geometry sculpting with view-dependent SDS, then Bootstrapped Score Distillation for texture. — [arXiv 2310.16818](https://arxiv.org/abs/2310.16818)
- **DreamFusion / SDS** (2022) [title] — [arXiv 2209.14988](https://arxiv.org/abs/2209.14988)
- **Cycle3D** (Jul 2024) [abs]: alternates a 2D diffusion generation module and a feed-forward reconstruction module inside the denoising loop; injects reference-view information into unseen views. — [arXiv 2407.19548](https://arxiv.org/abs/2407.19548)
- **IM-3D** (Feb 2024) [abs]: iterative multiview (video) diffusion and Gaussian-splat reconstruction with a robust image-based loss. — [arXiv 2402.08682](https://arxiv.org/abs/2402.08682)
- **Ouroboros3D** (Jun 2024) [abs]: jointly trained multi-view diffusion and reconstruction in a recursive loop via self-conditioning, to reduce train/inference data bias. — [arXiv 2406.03184](https://arxiv.org/abs/2406.03184)
- **3D-Adapter** (Oct 2024) [abs]: at each denoising step decodes multi-view features into 3D, re-renders RGBD and feeds it back ("3D feedback augmentation"). — [arXiv 2410.18974](https://arxiv.org/abs/2410.18974)
- **Dehallu3D** (Mar 2026) [abs]: plug-and-play refinement for hallucinated structural outliers in large reconstruction models; adjacent-view consistency + adaptive smoothness; proposes an Outlier Risk Measure metric. — [arXiv 2603.01601](https://arxiv.org/abs/2603.01601)
- **Sharp-It** (Dec 2024) [abs]: multi-view-to-multi-view diffusion that enriches renders of a low-quality 3D object, then re-reconstructs; supports controlled generation. — [arXiv 2412.02631](https://arxiv.org/abs/2412.02631)
- **ITS3D** (Nov 2025) [abs]: inference-time scaling for text-guided 3D diffusion; verifier-guided search over initial Gaussian noise with Gaussian normalization, SVD compression of the search space, and a singular-space reset; code stated available; per search snippet applied to TRELLIS and GaussianCube. Text-to-3D only; the verifier is text/aesthetic, not input-view fidelity. — [arXiv 2511.22456](https://arxiv.org/abs/2511.22456)
- **TRIM** (Nov 2025) [abs]: lightweight selector scores latent Gaussian primitives from multiple noises for early trajectory reduction; supports inference-time scaling for Gaussian diffusion. — [arXiv 2511.16642](https://arxiv.org/abs/2511.16642)
- **ShapeGen** (Nov 2025): search snippet states that verifier-based scaling is harder for image-to-3D because of the image/3D modality gap and lack of a general-purpose verifier (statement seen only in a search snippet, not in the abstract). — [arXiv 2511.20624](https://arxiv.org/abs/2511.20624)
- **DreamDPO** (Feb 2025) [abs]: optimization-based text-to-3D; builds pairs on the fly, ranks with a reward model or LMM, optimizes the 3D representation with a preference loss. Not a model fine-tune; text-to-3D only. ICML 2025 per search result. — [arXiv 2502.04370](https://arxiv.org/abs/2502.04370)

### Inferences
- Best-of-N with a reprojection verifier (silhouette IoU against the input mask, plus depth agreement against MoGe) is the cheapest method applicable to TRELLIS and Hunyuan3D (stochastic) with no new code beyond our renderer; it does nothing for TripoSR (deterministic). Combined with ITS3D-style noise search it becomes a test-time scaling curve we can report.
- Since InpaintSLat says TRELLIS structure is sensitive to initial noise, noise search over the SS stage alone (cheap; SLAT stage run only for the winner) is plausible.
- Caveat: a verifier on the visible view cannot reward correct hidden-side geometry (our O view); it only addresses V/P cases.

### Gaps
- No paper found that does best-of-N for image-to-3D with an input-view reprojection verifier and reports fidelity gains.
- Runtime and code for Magic123/DreamCraft3D/Cycle3D not verified this session.

## 3. Preference / reward fine-tuning for 3D generators

### Takeaway
Reward fine-tuning of native 3D generators exists and is maturing (DSO on TRELLIS/Hunyuan-type generators with DPO/DRO and no GT 3D; Nabla-R2D3 with 2D rewards; DeepMesh, Mesh-Pro, Flow3D-Pro/DHO for meshes; Carve3D for multi-view diffusion with a reconstruction-consistency reward). An input-view reprojection reward fits these frameworks and needs no GT 3D. Plain GRPO is reported to give limited gains in 3D.

### Cited Findings
- **DSO** (Mar 2025) [abs]: fine-tunes a 3D generator with simulator stability scores via DPO or a new Direct Reward Optimization (DRO) that needs no pairs; works "even without any ground-truth 3D objects", self-improving on its own outputs. Search result (CVF page) says it targets TRELLIS and Hunyuan3D 2.0; ICCV 2025. Strongest template for I3 with a non-GT reward (swap stability for input-view agreement). — [arXiv 2503.22677](https://arxiv.org/abs/2503.22677)
- **Nabla-R2D3** (Jun 2025) [abs]: RL alignment of 3D-native diffusion models using only 2D rewards, based on Nabla-GFlowNet; reports higher rewards and less prior forgetting within a few fine-tuning steps where vanilla baselines fail to converge or reward-hack. — [arXiv 2506.15684](https://arxiv.org/abs/2506.15684)
- **Flow Matching Reinforcement for 3D Mesh Generation via Dynamic Homing Optimization (DHO / Flow3D-Pro)** (Oct 2026) [abs]: states that DPO-, GRPO- and NFT-style objectives "yield limited gains in geometric quality" in 3D; DHO pulls negative trajectories toward matched positive targets with a time-aware corrective velocity; Flow3D-Pro is an image-to-3D geometry model. — [arXiv 2610.01233](https://arxiv.org/abs/2610.01233)
- **DeepMesh** (Mar 2025) [abs]: autoregressive artist meshes with DPO; preference pairs scored by human evaluation plus 3D metrics. — [arXiv 2503.15265](https://arxiv.org/abs/2503.15265)
- **Mesh-Pro** (Feb 2026) [abs]: asynchronous online RL (3.75x faster than synchronous), ARPO algorithm, ray-based reward for geometric integrity. — [arXiv 2603.00526](https://arxiv.org/abs/2603.00526)
- **Are We Ready for RL in Text-to-3D Generation?** (Dec 2025) [abs]: first systematic RL study for text-to-3D autoregressive generation across reward designs and algorithms (Hi-GRPO per search snippet). — [arXiv 2512.10949](https://arxiv.org/abs/2512.10949)
- **DreamReward** (Mar 2024) [abs]: 25k expert comparisons, Reward3D reward model, reward feedback learning for text-to-3D. — [arXiv 2403.14613](https://arxiv.org/abs/2403.14613)
- **DreamCS** (Jun 2025) [abs]: argues 2D-render reward models carry a "2D bias" causing geometric artifacts; builds 3D-MeshPref and RewardCS trained directly on meshes. — [arXiv 2506.09814](https://arxiv.org/abs/2506.09814)
- **Carve3D** (Dec 2023) [abs]: RL fine-tuning of multi-view diffusion with a Multi-view Reconstruction Consistency reward (compare generated views to NeRF re-renders). A reward needing no GT 3D. — [arXiv 2312.13980](https://arxiv.org/abs/2312.13980)
- **MVReward** (Dec 2024) [abs]: human-preference reward for multi-view diffusion models. — [arXiv 2412.06614](https://arxiv.org/abs/2412.06614)
- **Flow-GRPO** (May 2025) [abs]: online policy-gradient RL for flow matching via ODE-to-SDE conversion and denoising reduction. Required machinery for GRPO on TRELLIS/Hunyuan (deterministic ODE samplers). — [arXiv 2505.05470](https://arxiv.org/abs/2505.05470)
- **Diffusion-DPO** (Nov 2023) [title] — [arXiv 2311.12908](https://arxiv.org/abs/2311.12908)
- **GPTEval3D** (Jan 2024) [title]: GPT-4V as a human-aligned evaluator for text-to-3D. — [arXiv 2401.04092](https://arxiv.org/abs/2401.04092)
- **SAM 3D** (Nov 2025) [abs]: multi-stage training "that combines synthetic pretraining with real-world alignment"; at least 5:1 human-preference win rate on real-world objects. Whether alignment used DPO was not checked. — [arXiv 2511.16624](https://arxiv.org/abs/2511.16624)

### Inferences
- I3 can be framed DSO-style: generate N samples on violation renders, score with input-view silhouette/depth agreement (and optionally part count from a part segmenter), DPO/DRO with LoRA. This avoids GT 3D and avoids the "train on synthetic GT" leak if desired.
- Reward hacking risk: a silhouette-only reward can be satisfied by thin or flat geometry; Nabla-R2D3 explicitly reports reward hacking in baselines.

### Gaps
- No paper found that RL-fine-tunes TRELLIS or Hunyuan3D for input-image fidelity specifically.
- Whether DSO released LoRA weights/code: not checked.

## 4. Fine-tuning on OOD / counterfactual shapes; part-aware generation

### Takeaway
Part-aware generators (PartCrafter, OmniPart, PartPacker, PartGen, HoloPart, BANG) make part count and layout explicit; OmniPart conditions on planned part bounding boxes from 2D masks, which is a direct handle for "5 legs" (inference). They are trained models (often adapted from TRELLIS-like backbones), not training-free. Editing pipelines (Nano3D, VoxHammer) can mass-produce counterfactual training pairs.

### Cited Findings
- **PartCrafter** (Jun 2025) [abs]: jointly denoises multiple part meshes from one image; builds on a pretrained 3D mesh DiT; reports generating parts not directly visible in input images. — [arXiv 2506.05573](https://arxiv.org/abs/2506.05573)
- **OmniPart** (Jul 2025) [abs]: stage 1 autoregressive planning of a variable-length sequence of part bounding boxes guided by 2D part masks; stage 2 spatially-conditioned rectified flow adapted from a pretrained holistic 3D generator; user-defined part granularity. — [arXiv 2507.06165](https://arxiv.org/abs/2507.06165)
- **PartPacker** (Jun 2025) [abs]: dual volume packing allows an arbitrary number of parts from one image. — [arXiv 2506.09980](https://arxiv.org/abs/2506.09980)
- **HoloPart** (Apr 2025) [abs]: completes incomplete segmented parts into full 3D parts (3D part amodal segmentation). — [arXiv 2504.07943](https://arxiv.org/abs/2504.07943)
- **BANG** (Jul 2025) [search result, ACM TOG 44(4)]: fine-tunes a pretrained latent diffusion model with an exploded-view adapter; spatial prompts (bounding boxes, surface regions) steer decomposition. — [arXiv 2507.21493](https://arxiv.org/abs/2507.21493)
- **PartGen** (Dec 2024) [abs]: multi-view diffusion segments views into parts, then part-level reconstruction. — [arXiv 2412.18608](https://arxiv.org/abs/2412.18608)
- **Amodal3R** (Mar 2025) [abs]: extends a "foundation" 3D generative model with mask-weighted cross-attention and occlusion-aware attention, trained only on synthetic data. Example of light architectural fine-tuning on a TRELLIS-like model. — [arXiv 2503.13439](https://arxiv.org/abs/2503.13439)
- **Nano3D-Edit-100k** (from Nano3D) [abs]: 100k+ 3D editing pairs from a training-free TRELLIS editor. — [arXiv 2510.15019](https://arxiv.org/abs/2510.15019)

### Inferences
- A part-count check (segment the output with a 3D part segmenter, compare leg count with a 2D count from the image) could serve as a reward or verifier for section 2/3 without GT 3D.

### Gaps
- No paper found that fine-tunes on deliberately atypical / counterfactual shapes to reduce prior regression and measures it.
- Whether these part models were tested on atypical part counts: not checked.

## 5. Multi-view intermediate pipelines, and evidence that models ignore input

### Takeaway
Evidence that single-view 3D models rely on recognition/priors goes back to Tatarchenko 2019 and REFINE 2021; Cue3D (NeurIPS 2025) quantifies cue reliance in modern generators and finds over-reliance on silhouettes and that shape meaningfulness drives generalization. No found paper directly shows multi-view pipelines follow atypical evidence better than native 3D generators.

### Cited Findings
- **Tatarchenko et al. 2019** [abs]: classification and retrieval baselines beat state-of-the-art single-view reconstruction; encoder-decoders are "statistically indistinguishable" from these baselines, i.e. recognition rather than reconstruction. — [arXiv 1905.03678](https://arxiv.org/abs/1905.03678)
- **REFINE** [abs]: "nearest-neighbor" behaviour shows as input inconsistency and poor domain generalization. — [arXiv 2108.09911](https://arxiv.org/abs/2108.09911)
- **Cue3D** (Nov 2025; NeurIPS 2025 per proceedings) [abs]: model-agnostic benchmark perturbing shading, texture, silhouette, perspective, edges, local continuity across seven methods (regression, multi-view, native 3D); "shape meaningfulness, not texture, dictates generalization"; shading crucial; "over-reliance on provided silhouettes"; different sensitivities by model family. Search result: evaluated on GSO and Toys4K. — [arXiv 2511.22121](https://arxiv.org/abs/2511.22121)
- Multi-view pipelines (titles/abstracts verified): Zero-1-to-3 [title] [2303.11328](https://arxiv.org/abs/2303.11328); Zero123++ [title] [2310.15110](https://arxiv.org/abs/2310.15110); InstantMesh [abs] (multi-view diffusion + sparse-view LRM, <10 s) [2404.07191](https://arxiv.org/abs/2404.07191); SV3D [title] [2403.12008](https://arxiv.org/abs/2403.12008); LGM [title] [2402.05054](https://arxiv.org/abs/2402.05054); Unique3D [title] [2405.20343](https://arxiv.org/abs/2405.20343); MV-Adapter [title] [2412.03632](https://arxiv.org/abs/2412.03632); Kiss3DGen [abs] (2D diffusion generates multi-view + normal "3D bundle image") [2503.01370](https://arxiv.org/abs/2503.01370); Hi3DGen [abs] (image-to-normal then normal-regularized latent diffusion; a "normal bridge" makes geometry depend on an explicit 2.5D estimate) [2503.22236](https://arxiv.org/abs/2503.22236); Repaint123 [title] [2312.13271](https://arxiv.org/abs/2312.13271).
- Dehallu3D attributes hallucinated outliers in large reconstruction models to "sparsely generated multi-view images" with large viewpoint gaps — i.e. multi-view intermediates introduce their own errors. — [arXiv 2603.01601](https://arxiv.org/abs/2603.01601)
- **TRELLIS** supports multi-image conditioning (paper and repo; not re-checked this session) — [arXiv 2412.01506](https://arxiv.org/abs/2412.01506). Base models: TripoSR [2403.02151](https://arxiv.org/abs/2403.02151), Hunyuan3D 2.0 [2501.12202](https://arxiv.org/abs/2501.12202) (abstract: shape model "aims to create geometry that properly aligns with a given condition image"), 2.1 [2506.15442](https://arxiv.org/abs/2506.15442), 2.5 [2506.16504](https://arxiv.org/abs/2506.16504), LRM [2311.04400](https://arxiv.org/abs/2311.04400) [title].

### Inferences
- Cue3D's silhouette finding predicts a V-view anomaly whose silhouette clearly shows the extra/missing part should be followed more often than one visible only via shading; worth stratifying our V cases by silhouette visibility.
- Hi3DGen-style normal bridging is a candidate mechanism: an explicit 2.5D estimate may carry the anomaly more faithfully than DINOv2 tokens (untested).

### Gaps
- No direct comparison found of multi-view-intermediate vs native 3D generators on atypical/counterfactual objects.

## 6. CFG scale / schedule and when structure forms in 3D flow models

### Takeaway
No 3D-specific CFG schedule study was found. 2D evidence consistently says guidance at high-noise (early) steps is harmful or disproportionate (limited-interval guidance, CFG-Zero*, MAMBO-G), while InpaintSLat reports TRELLIS-type structure is set early and is noise-sensitive. Together these suggest I1 should test guidance specifically in the early SS-stage steps.

### Cited Findings
- **Limited-interval guidance** (Apr 2024) [abs]: guidance "harmful toward the beginning (high noise), largely unnecessary toward the end, only beneficial in the middle"; ImageNet-512 FID 1.81 to 1.40. — [arXiv 2404.07724](https://arxiv.org/abs/2404.07724)
- **CFG-Zero*** (Mar 2025) [abs]: for flow matching, CFG can push samples toward wrong trajectories when the flow estimate is inaccurate; optimized scale plus zeroing the first ODE steps. — [arXiv 2503.18886](https://arxiv.org/abs/2503.18886)
- **MAMBO-G** (Aug 2025) [abs]: standard CFG applies disproportionately large early updates; modulates scale by update-to-prediction magnitude ratio. — [arXiv 2508.03442](https://arxiv.org/abs/2508.03442)
- **CFG++** (Jun 2024) [abs]: high-scale CFG problems attributed to off-manifold behaviour; manifold-constrained fix. — [arXiv 2406.08070](https://arxiv.org/abs/2406.08070)
- **APG** (Oct 2024) [abs]: decompose the CFG update into parallel and orthogonal parts; down-weight the parallel part to stop oversaturation. — [arXiv 2410.02416](https://arxiv.org/abs/2410.02416)
- **InpaintSLat** (see section 1): structure established early in structured 3D latent diffusion and sensitive to initial noise. — [arXiv 2605.00664](https://arxiv.org/abs/2605.00664)
- **Stage-wise Dynamics of CFG** (Sep 2025) [search snippet only]: early high-noise stage where guidance induces "initialization bias". — [arXiv 2509.22007](https://arxiv.org/abs/2509.22007) (ID from search result; title not checked on arXiv this session)

### Inferences
- If structure is fixed early and early guidance is where CFG overshoots, then a prior-dominated SS sample may be produced before guidance helps; I1 should sweep guidance intervals over the SS stage and measure violation recall per interval.
- APG/CFG++ are cheap drop-ins for testing whether high CFG on TRELLIS/Hunyuan helps fidelity without artifacts.

### Gaps
- No paper found measuring CFG scale effects on geometry faithfulness in TRELLIS, Hunyuan3D or any 3D flow model.
- Default CFG values and schedules in TRELLIS/Hunyuan repos were not re-checked this session.

## Quick fit table (inference; code availability unverified unless noted)

| Method | Training-free | TripoSR | TRELLIS | Hunyuan3D | Needs |
|---|---|---|---|---|---|
| Observation-likelihood occupancy guidance (2609.10531) | yes | no | yes (SS stage; tested on SAM 3D) | needs SDF decode | depth/partial geometry |
| SpaceControl / GuideFlow3D / FlowDPS / FlowChef | yes | no | yes | yes (flow) | differentiable loss |
| Noise search / best-of-N (ITS3D, InpaintSLat) | yes | no (deterministic) | yes | yes | verifier |
| Depth-matching refinement (2610.11187), REFINE | yes / per-instance opt | yes | yes | yes | depth map; symmetry assumption |
| SDS refinement (Magic123, DreamCraft3D) | per-object opt | yes (as init) | yes | yes | minutes to hours |
| DSO-style DPO/DRO, Nabla-R2D3, Flow-GRPO | no (LoRA/fine-tune) | possible (regression loss) | yes (DSO tested) | yes (DSO tested) | reward without GT |
| Part-aware generators (OmniPart etc.) | no | n/a | related backbones | n/a | part masks |

# 2D diffusion / flow methods that reduce prior override (catalog for transfer to image-to-3D)

Scope note: how things were checked (session 2026-11-25). The arXiv ID and title of every paper marked [V] were checked with the arXiv API (export.arxiv.org) or an arXiv search result this session, and its abstract was read when a number is quoted. [V-id] means only the ID and title were checked; mechanism details come from memory of the paper. [U] means the ID was not checked this session. Numbers are quoted only from abstracts or search snippets that were read this session.

Local code check (TRELLIS submodule in this repo, `baselines/trellis/TRELLIS`):
- `trellis/pipelines/trellis_image_to_3d.py:156` sets `neg_cond = torch.zeros_like(cond)`. The CFG "negative" is a zero DINOv2 token tensor, not a text prompt.
- `trellis/pipelines/samplers/guidance_interval_mixin.py` already implements interval CFG: guidance applies only when `cfg_interval[0] <= t <= cfg_interval[1]`, with output `(1+w)*pred - w*neg_pred`.
- `flow_euler.py` defines `FlowEulerGuidanceIntervalSampler` with default `cfg_interval=(0.0, 1.0)`.
- Not checked: the values the released `pipeline.json` sets. From memory they are cfg 7.5 for the sparse structure (SS) stage and 3 for the SLAT stage, with interval (0.5, 1.0), but this is unverified (no checkpoint config was read).

## Q1. Count and structure faithfulness in T2I (counting, attention, self-guidance, noise optimization, best-of-N, search)

### Takeaway
There are three training-free families. All have been shown to fix "wrong count / missing part" failures in 2D.
- Gradient guidance from an external or internal signal (a counting network, attention maps, internal features), applied to the noisy latent or the x0 estimate during the early and middle steps.
- Optimizing the initial noise (InitNO, ReNO).
- Search over noises with a verifier (Ma et al. 2025), which scales with compute and needs no gradients.

For an image-conditioned 3D model, the most direct analogues are:
- A differentiable "part/leg count" or silhouette verifier on the x0 prediction (I2 already plans this).
- Best-of-N or noise search using a verifier that compares renders of the predicted shape to the input image only (no ground truth needed).

### Cited Findings
**Counting-specific methods**
- **Counting Guidance** (Kang et al., 2023). Training-free. A reference-less, class-agnostic counting network scores the predicted clean image at each step. Its gradient refines the predicted noise. Per-object attention-map masks handle prompts with several object types (e.g. "five apples and ten lemons"). Fixes count errors. [V] — [arXiv 2306.17567](https://arxiv.org/abs/2306.17567)
- **Make It Count / CountGen** (Binyamin et al., 2024).
  - Finds diffusion-internal features that carry object-instance identity and uses them to count instances during denoising, detecting over- and under-generation.
  - Under-generation is fixed by a small trained model that predicts the shape and location of a missing instance from the layout of the existing ones. Its output then guides denoising.
  - Uses the diffusion model's own layout prior (seed- and prompt-dependent), not an external layout.
  - The abstract reports it "strongly outperforms" baselines on count accuracy on two benchmarks; exact numbers were not read this session. [V]
  - [arXiv 2406.10210](https://arxiv.org/abs/2406.10210)
- **Teaching CLIP to Count to Ten** (Paiss et al., 2023). Light fine-tuning of the text encoder. Adds a counting-contrastive loss over automatically made counterfactual captions with wrong counts (an image of 3 dogs vs "Six dogs"). Introduces CountBench. The abstract says they also use the counting-aware CLIP to improve T2I counting. Fixes the encoder's count blindness, not the generator. [V] — [arXiv 2302.12066](https://arxiv.org/abs/2302.12066)
- **CountDiffusion** (2025). Training-free. A counting model checks an intermediate x0 prediction and steers generation toward the right count. Plug-in for any diffusion T2I model. [V-id] — [arXiv 2505.04347](https://arxiv.org/abs/2505.04347)
- **CountCluster** (2025). Training-free count control by clustering cross-attention maps; no external counter. [V-id] — [arXiv 2508.10710](https://arxiv.org/abs/2508.10710)
- **CountSteer** (Nov 2025). Training-free steering of cross-attention hidden states. A search snippet reports about a 4% gain in count accuracy with no loss in visual quality. Only the snippet was read, not the paper. — [arXiv 2511.11253](https://arxiv.org/abs/2511.11253)

**Attention-based methods ("generative semantic nursing")**
- **Attend-and-Excite** (Chefer et al., 2023). Training-free. At each early step, the latent is updated by gradient descent so that every subject token's maximum cross-attention activation is large. Fixes "catastrophic neglect", where an object in the prompt is dropped. Cost: an extra backward pass per guided step. [V-id] — [arXiv 2301.13826](https://arxiv.org/abs/2301.13826)
- **Divide & Bind** (Li et al., 2023). Adds an "attendance" loss (encourages multiple attention peaks, so it helps with several instances) and a "binding" loss for attributes. Extends Attend-and-Excite to complex prompts. [V] — [arXiv 2307.10864](https://arxiv.org/abs/2307.10864)
- **Training-Free Layout Control with Cross-Attention Guidance** (Chen et al., 2023). Backward guidance pushes cross-attention mass into user boxes. [V-id] — [arXiv 2304.03373](https://arxiv.org/abs/2304.03373)
- **BoxDiff** (Xie et al., 2023). Inner-box, outer-box and corner constraints on cross-attention. Training-free. [V-id] — [arXiv 2307.10816](https://arxiv.org/abs/2307.10816)
- **Attention Refocusing** (Phung et al., 2023). Cross- and self-attention refocusing losses toward a layout produced by an LLM. [V-id] — [arXiv 2306.05427](https://arxiv.org/abs/2306.05427)
- **LLM-grounded Diffusion (LMD)** (Lian et al., 2023). An LLM writes a box layout, then layout-grounded generation follows. Targets numeracy and spatial prompts. [V-id] — [arXiv 2305.13655](https://arxiv.org/abs/2305.13655)
- **Self-correcting LLM-controlled Diffusion (SLD)** (Wu et al., 2023). Closed loop: generate, have an LLM and detector assess alignment, then apply latent-level edits (add, delete, move objects). Training-free. The abstract says it "can rectify a majority of incorrect generations, particularly in generative numeracy, attribute binding, and spatial relationships." [V] — [arXiv 2311.16090](https://arxiv.org/abs/2311.16090)

**Self-guidance and universal guidance**
- **Diffusion Self-Guidance** (Epstein et al., 2023). Training-free. Object shape, location, size and appearance are read from internal attention and activations, and energies on them steer sampling like classifier guidance with no extra model. Supports moving or resizing objects and transferring layout from one image to another. [V] — [arXiv 2306.00986](https://arxiv.org/abs/2306.00986)
- **Universal Guidance** (Bansal et al., 2023). Guides with any off-the-shelf differentiable network (segmenter, detector, face recognizer) applied to the x0 estimate. Adds forward guidance, backward guidance and per-step "self-recurrence" (re-noise and repeat) to make guidance stick. This is the generic template for I2-style silhouette guidance. [V-id] — [arXiv 2302.07121](https://arxiv.org/abs/2302.07121)

**Noise optimization**
- **InitNO** (Guo et al., CVPR 2024). Training-free.
  - Scores the initial noise with a cross-attention response score and a self-attention conflict score, splitting the noise space into "valid" and "invalid" regions.
  - Optimizes the initial noise toward the valid region before sampling.
  - Fixes subject neglect and mixing.
  - [V] — [arXiv 2404.04650](https://arxiv.org/abs/2404.04650)
- **ReNO** (Eyring et al., NeurIPS 2024). Gradient ascent on the initial noise of one-step T2I models using one or more differentiable reward models, for 50 iterations within 20 to 50 seconds. Benchmarks: T2I-CompBench and GenEval. ReNO-enhanced one-step models are preferred nearly twice as often as SDXL in user studies and are on par with SD3 8B. Warns that reward fine-tuning invites reward hacking. [V] — [arXiv 2406.04312](https://arxiv.org/abs/2406.04312)
- **Golden Noise for Diffusion Models** (Zhou et al., 2024). Learns a small network that maps random noise to "golden" noise for a prompt. A light-training alternative to optimizing noise per sample. [V-id] — [arXiv 2411.09502](https://arxiv.org/abs/2411.09502)

**Search and best-of-N**
- **Inference-Time Scaling for Diffusion Models beyond Scaling Denoising Steps** (Ma et al., 2025).
  - Frames inference as a search for better noises along two axes: verifiers and search algorithms (random search = best-of-N, zero-order search, search over paths).
  - Increasing inference compute gives "substantial improvements" on class-conditional ImageNet and on T2I.
  - The abstract notes that no single verifier configuration is best for every task.
  - Exact gains were not read this session.
  - [V] — [arXiv 2501.09732](https://arxiv.org/abs/2501.09732)

### Inferences
- **The cheapest transfer to TRELLIS stage 1** is best-of-N or zero-order noise search over the sparse-structure noise. The verifier would render the occupancy (or the decoded mesh) from the input camera estimate and score silhouette IoU or keypoint agreement against the input image. This uses only the input image, so the "no ground truth" rule holds. It cannot help the O view (hidden anomaly), because the verifier sees nothing there.
- **Counting-guidance style verifiers** (a differentiable leg or armrest counter on 2D renders of the x0 prediction) need a counter that is trained or obtained from a VLM. This conflicts with "no GT" only if the count comes from the object. A count read off the input image (V view) is allowed.
- **Attention-based methods transfer** as "image-token attention excitation". In TRELLIS, the DINOv2 patch tokens covering the anomalous region (e.g. the 5th leg) could be pushed to receive high cross-attention from the voxel tokens in the early steps. This is speculative; no 3D paper doing this was found in this session.
- **Universal Guidance's self-recurrence** (re-noise and repeat a step) is worth copying into I2, because guidance on a flow model with few steps (TRELLIS uses about 25 Euler steps; value from memory, unverified) may not persist otherwise.

### Gaps
- Exact count-accuracy numbers for CountGen, Counting Guidance and Attend-and-Excite were not read this session (abstracts give no numbers).
- The best-performing verifier and search combination in Ma et al. was not read (abstract is truncated).
- No source was found applying counting or attention-excitation guidance to an image-to-3D flow model.

## Q2. Guidance variants that change the prior vs condition balance, and which timesteps decide structure

### Takeaway
Guidance can be "too much, too early". Constant high CFG harms the early (high-noise) steps and mainly buys mode-seeking. Limiting it to an interval, raising it monotonically, projecting it (APG), constraining it to the manifold (CFG++), or replacing the unconditional branch with a weak model (autoguidance) all change the fidelity, diversity and prior trade-off. The 2D evidence that shape and layout are fixed in the first roughly 10 to 20% of denoising, while fine detail comes later, supports targeting the condition at the early and middle structure window. TRELLIS already ships interval-CFG code, so I1 is a parameter sweep, not new code.

### Cited Findings
**CFG schedules and limits**
- **Classifier-Free Guidance** (Ho & Salimans, 2022). The baseline: extrapolate from the unconditional to the conditional prediction. [V-id] — [arXiv 2207.12598](https://arxiv.org/abs/2207.12598)
- **Guidance interval** (Kynkäänniemi et al., NeurIPS 2024).
  - Finding: "guidance is clearly harmful toward the beginning of the chain (high noise levels), largely unnecessary toward the end (low noise levels), and only beneficial in the middle."
  - Restricting guidance to a middle band of noise levels cut the ImageNet-512 FID record from 1.81 to 1.40 and also helps SDXL.
  - Training-free; saves compute.
  - [V] — [arXiv 2404.07724](https://arxiv.org/abs/2404.07724)
- **Analysis of CFG weight schedulers** (Wang et al., 2024). "Simple, monotonically increasing weight schedulers consistently lead to improved performances", in one line of code. Parametrized schedulers tuned for one model do not generalize. [V] — [arXiv 2404.13040](https://arxiv.org/abs/2404.13040)
- **CFG++** (Chung et al., ICLR 2025).
  - Attributes CFG failures (mode collapse at high scale, non-invertible DDIM) to off-manifold extrapolation.
  - Reformulates guidance as an inverse problem with a small guidance scale λ in [0, 1].
  - No extra compute. Improves T2I, DDIM inversion and editing.
  - [V] — [arXiv 2406.08070](https://arxiv.org/abs/2406.08070); code [github.com/CFGpp-diffusion/CFGpp](https://github.com/CFGpp-diffusion/CFGpp)
- **Adaptive Projected Guidance (APG)** (Sadat et al., 2024).
  - Splits the CFG update into parts parallel and orthogonal to the conditional prediction. The parallel part causes oversaturation; the orthogonal part improves quality.
  - Down-weights the parallel part and adds rescaling and momentum.
  - Allows higher guidance scales without artifacts. Improves FID, recall and saturation. Practically free.
  - [V] — [arXiv 2410.02416](https://arxiv.org/abs/2410.02416)
- **CADS, condition-annealed sampling** (Sadat et al., ICLR 2024).
  - Adds scheduled, monotonically decreasing Gaussian noise to the conditioning vector during inference.
  - Raises diversity at high CFG with little quality loss. Reaches ImageNet FID 1.70 at 256 px and 2.31 at 512 px.
  - Relevant as a deliberate weakening of the condition early on. That is the opposite of what we want for V-view fidelity, but a useful ablation.
  - [V] — [arXiv 2310.17347](https://arxiv.org/abs/2310.17347)
- **ICG / TSG** (Sadat et al., 2024). Independent condition guidance uses a random condition instead of the null one, so no special training is needed. Time-step guidance perturbs the timestep embedding. [V] — [arXiv 2407.02687](https://arxiv.org/abs/2407.02687)

**Autoguidance and structure-perturbation guidance**
- **Autoguidance** (Karras et al., NeurIPS 2024).
  - Guides with "a smaller, less-trained version of the model itself" instead of the unconditional model.
  - Gives quality gains without the loss of variation that CFG causes. Record ImageNet FIDs: 1.01 at 64 px and 1.25 at 512 px.
  - Insight: CFG's quality boost and its mode-seeking are separable.
  - [V] — [arXiv 2406.02507](https://arxiv.org/abs/2406.02507)
- **Self-Attention Guidance (SAG)** (Hong et al., ICCV 2023). Guides away from a prediction on an input blurred in high-attention regions. Training-free. [V-id] — [arXiv 2210.00939](https://arxiv.org/abs/2210.00939)
- **Perturbed-Attention Guidance (PAG)** (Ahn et al., ECCV 2024).
  - Builds a "degraded-structure" prediction by replacing selected self-attention maps with identity, then guides away from it.
  - "Progressively enhance[s] the structure of samples."
  - Works unconditionally and with ControlNet given empty prompts.
  - Training-free; costs one extra forward pass.
  - [V] — [arXiv 2403.17377](https://arxiv.org/abs/2403.17377)

**Negative prompting and its timing**
- **"Understanding the Impact of Negative Prompts: When and How Do They Take Effect?"** (Ban et al., ECCV 2024).
  - Negative prompts act late (delayed effect): in their example the positive concept is placed by about step 4, while the negative prompt only attends to the right place by about step 8.
  - They remove concepts by "neutralization" (cancellation in latent space).
  - Applied too early, a negative prompt can induce the very concept it is meant to remove.
  - The authors recommend applying negative prompts in the middle of sampling.
  - [V via search snippet; abstract not read] — [arXiv 2406.02965](https://arxiv.org/abs/2406.02965)
- **VSF, Value Sign Flip** (2025). Negative guidance for few-step models by flipping the sign of attention values for the negative prompt. Notes that dynamic negative guidance has been studied by only a few papers. [V-id via search] — [arXiv 2508.10931](https://arxiv.org/abs/2508.10931)

**When structure is decided**
- **Towards Understanding the Working Mechanism of T2I Diffusion** (Yi et al., 2024). "The shape of image is reconstructed after the first few denoising steps, and then the image is filled with details." Low-frequency (shape) signal is set early. In the early stage the image is mostly decided by the [EOS] token, and the text's information is "already conveyed in this stage". [V] — [arXiv 2405.15330](https://arxiv.org/abs/2405.15330)
- **Multi-attribute inversion (MATTE)** (Agarwal et al., 2023). The layout is fixed in the very first denoising stage, mainly by coarse U-Net layers; object semantics come later. [V via search snippet] — [arXiv 2311.11919](https://arxiv.org/abs/2311.11919)
- **CAST** (2026, arXiv preprint). Along the Tweedie estimates, CLIP similarity rises steeply over the first 10 to 20% of denoising and then plateaus. The transition point is model-specific. [search snippet only; not verified further] — [arXiv 2609.39441](https://arxiv.org/abs/2609.39441)

### Inferences
- **Tension for I1.** Kynkäänniemi et al. find guidance harmful at the highest noise levels, measured as FID, i.e. distribution quality. The structure literature says the earliest steps decide shape. Our goal is condition fidelity for atypical structure, not FID, so the best interval for us may sit earlier than the FID-optimal one. Treat the interval endpoints as swept hyperparameters per stage (SS vs SLAT). The prediction that "earlier is better for leg count" is an inference, not a cited result.
- **Negative guidance in TRELLIS cannot be "against the category noun".** The image model's negative branch is a zero tensor of DINOv2 tokens (checked in code). The image analogue is a negative image condition: DINOv2 tokens of a typical chair, or of the input with the anomaly inpainted away. That is not ground truth, so the constraint holds. Per Ban et al., apply it mid-trajectory and not at t near 1, to avoid the "inducing" effect. Text negatives only apply to Hunyuan3D or TRELLIS text variants that have a text branch; check before planning.
- **Autoguidance maps naturally onto TRELLIS.** Guide with an earlier checkpoint or the smaller TRELLIS variant as the "bad model". It may sharpen condition-following without pushing harder toward the category mode, unlike high CFG, which is mode-seeking. Whether a smaller TRELLIS checkpoint shares a compatible latent space is unverified.
- **APG or CFG++** may let I1 use higher condition strength in the structure window without artifacts. Both are drop-in changes to `_inference_model`.

### Gaps
- No source was found measuring, for any image-to-3D model, at which flow timesteps topology (part count) is decided. This needs our own measurement, e.g. by swapping the condition at step k.
- PAG/SAG in DiT or flow 3D models (where to perturb attention) is untested in the literature found.
- The actual released TRELLIS `cfg_interval` values were not read from `pipeline.json` this session.

## Q3. Image-conditioned faithfulness: adapter scale, ControlNet, inversion and editing fidelity, rare or counterfactual concepts

### Takeaway
In 2D, image-condition strength is a direct knob:
- IP-Adapter scale and ControlNet conditioning scale.
- Structure preservation in editing comes from inversion quality (null-text inversion, CFG++ inversion) and from injecting attention or features from the source image.

The rare-concept literature (R2F, RAVEL, Commonsense-T2I, Dream the Impossible) shows the same failure we see: models fall back to the frequent composition. The fix that worked in 2D (R2F) is to anchor the early, layout-forming steps on a frequent, related concept and switch to the rare one later. For 3D that suggests "generate the typical chair layout, then let the anomaly enter at mid steps" as one option. Its mirror image, keeping the input image dominant early, is the I1 hypothesis.

### Cited Findings
**Adapters and structural control**
- **IP-Adapter** (Ye et al., 2023). Decoupled cross-attention for image-prompt features; a scale parameter trades image vs text adherence. Light training of about 22M parameters (parameter count from memory). [V-id] — [arXiv 2308.06721](https://arxiv.org/abs/2308.06721)
- **ControlNet** (Zhang et al., ICCV 2023). Trainable copy of the encoder with zero-convolutions; conditions on edges, depth, pose or segmentation. Conditioning scale and guess mode control strength. [V-id] — [arXiv 2302.05543](https://arxiv.org/abs/2302.05543)
- **T2I-Adapter** (Mou et al., 2023). Light adapter for structural conditions. [V-id] — [arXiv 2302.08453](https://arxiv.org/abs/2302.08453)

**Inversion and editing fidelity**
- **Null-text Inversion** (Mokady et al., CVPR 2023). Optimizes the null-text embedding per step so that DDIM inversion with CFG reconstructs the real image exactly. This gives structure-preserving edits. [V-id] — [arXiv 2211.09794](https://arxiv.org/abs/2211.09794)
- **Prompt-to-Prompt** (Hertz et al., 2022). Injects cross-attention maps to keep layout while editing. [U] — [arXiv 2208.01626](https://arxiv.org/abs/2208.01626)
- **Proximal Guidance for tuning-free real-image editing** (Han et al., 2023). [V-id] — [arXiv 2306.05414](https://arxiv.org/abs/2306.05414)
- **CFG++** also improves DDIM inversion and editing (see Q2). [V] — [arXiv 2406.08070](https://arxiv.org/abs/2406.08070)

**Rare, counterfactual and "impossible" concepts**
- **Rare-to-Frequent (R2F)** (Park et al., ICLR 2025).
  - Training-free. An LLM maps each rare concept to a related frequent one. Sampling alternates between the rare and frequent prompts during the early steps, then uses the rare prompt only. The LLM picks the stop step according to the visual detail each concept needs.
  - Introduces RareBench.
  - Beats SD3.0 and FLUX "by up to 28.1%p in T2I alignment".
  - Their theory: exposing frequent concepts early "yields more accurate concept composition".
  - [V] — [arXiv 2410.22376](https://arxiv.org/abs/2410.22376); code [krafton-ai/Rare-to-Frequent](https://github.com/krafton-ai/Rare-to-Frequent)
- **RAVEL** (2024/2025). Graph-based retrieval augmentation for rare-concept generation and editing on SDXL, Flux and DALL-E 3. New benchmarks MythoBench, Rare-Concept-1K and NovelBench. [V-id via search] — [arXiv 2412.09614](https://arxiv.org/abs/2412.09614)
- **AAPB** (2026). Treats rare-concept generation and editing as one adaptive optimization targeting low-density regions. Evaluated on RareBench and FlowEdit. [search snippet only; date and details unverified] — [arXiv 2603.19158](https://arxiv.org/abs/2603.19158)
- **Commonsense-T2I** (Fu et al., 2024). Adversarial prompt pairs (e.g. lightbulb with vs without electricity). DALL-E 3 scores only 48.92% and SDXL 24.92%. GPT-enriched prompts do not fix it. This is evidence that T2I models default to the typical state against the condition. [V] — [arXiv 2406.07546](https://arxiv.org/abs/2406.07546)
- **Dream the Impossible: Outlier Imagination with Diffusion Models** (Du et al., NeurIPS 2023). Samples outliers by sampling low-likelihood text embeddings. [V-id] — [arXiv 2309.13415](https://arxiv.org/abs/2309.13415)

### Inferences
- **The TRELLIS analogue of the IP-Adapter or ControlNet scale** is the image CFG weight per stage. A cheap ablation: raise SS-stage CFG only inside the structure window, using APG or CFG++ to avoid artifacts, and measure violation recall@τ on the V view.
- **R2F is a caution and an idea.**
  - The caution: early steps dominated by a frequent concept fix the layout to that concept. That is what the 3D models seem to do with "chair".
  - The idea: R2F needs the frequent layout to be compatible with the rare target. A 5-leg chair shares most of the 4-leg layout, so an "R2F-style" schedule might work in 3D. It would start from the image condition and swap in an image with the anomaly emphasized mid-trajectory, e.g. the input image with the anomaly region contrast-enhanced, which is still not ground truth.
  - Untested; inference only.
- **Inversion fidelity has an analogue in 3D.** Partial noising of a coarse structure, followed by re-denoising (SDEdit-like), keeps structure only up to some noise level. Whether TRELLIS SS-stage inversion is accurate is unknown.

### Gaps
- No source was found on IP-Adapter-scale-style analyses for image-to-3D models.
- Atypical image-conditioned (not text-conditioned) 2D generation benchmarks were not found this session. "Tackling the generation of rare compositions" and "Prompting for rare concepts", as named by the user, could not be matched to a specific arXiv paper. The closest found are R2F, RAVEL and AAPB.

## Q4. Fine-tuning approaches (DPO, reward fine-tuning, RL, synthetic counterfactual data, debiasing frameworks)

### Takeaway
LoRA-compatible preference and reward fine-tuning is mature for diffusion models and now for flow-matching models.
- Flow-GRPO raised SD3.5-M GenEval (which includes counting) from 63% to 95% with online RL using a detector-based reward.
- Differentiable-reward methods (DRaFT, ReFL) backpropagate through sampling.
- DPO needs only preference pairs.

Debiasing work (Fair Diffusion, distributional-alignment fine-tuning) frames the problem as shifting the output distribution toward a target, which matches "lower prior override" as a distributional goal. Counterfactual hard negatives (CLIP counting) are a precedent for I3 synthetic-violation data.

### Cited Findings
**Reward and RL fine-tuning**
- **Flow-GRPO** (Liu et al., NeurIPS 2025).
  - First online policy-gradient RL for flow-matching models: an ODE-to-SDE conversion gives stochasticity for exploration, and "Denoising Reduction" trains with fewer steps.
  - GenEval accuracy for SD3.5-M goes from 63% to 95%, with "nearly perfect object counts". Visual text rendering goes from 59% to 92%.
  - DrawBench image quality "essentially unchanged".
  - [V via search snippet] — [arXiv 2505.05470](https://arxiv.org/abs/2505.05470); code [yifan123/flow_grpo](https://github.com/yifan123/flow_grpo)
- **DDPO** (Black et al., 2023). Treats denoising as a multi-step MDP and applies policy gradients with non-differentiable rewards (VLM-based alignment, compressibility). [V-id] — [arXiv 2305.13301](https://arxiv.org/abs/2305.13301)
- **DPOK** (Fan et al., NeurIPS 2023). RL with a KL regularizer to the pretrained model. [V-id] — [arXiv 2305.16381](https://arxiv.org/abs/2305.16381)
- **DRaFT** (Clark et al., ICLR 2024). Backpropagates a differentiable reward through the full sampling chain. DRaFT-K truncates to the last K steps; DRaFT-LV is a K=1 low-variance variant. Outperforms RL-based approaches on aesthetics for SD1.4 and works with LoRA. [V] — [arXiv 2309.17400](https://arxiv.org/abs/2309.17400)
- **ImageReward / ReFL** (Xu et al., NeurIPS 2023). Human-preference reward model trained on 137k expert comparisons. ReFL tunes the diffusion model directly against the scorer at a late denoising step. [V] — [arXiv 2304.05977](https://arxiv.org/abs/2304.05977)
- **Aligning T2I Models using Human Feedback** (Lee et al., 2023). Reward-weighted likelihood fine-tuning; includes count prompts. [V-id] — [arXiv 2302.12192](https://arxiv.org/abs/2302.12192)

**Preference fine-tuning**
- **Diffusion-DPO** (Wallace et al., CVPR 2024). DPO reformulated with the diffusion ELBO. Trained on Pick-a-Pic with 851K pairs on SDXL-1.0. Beats base SDXL and SDXL with refiner in human evaluation of visual appeal and prompt alignment. Needs only preference pairs, no reward model. [V] — [arXiv 2311.12908](https://arxiv.org/abs/2311.12908)

**Debiasing frameworks**
- **Fair Diffusion** (Friedrich et al., 2023). Training-free, post-deployment shifting of a bias toward chosen proportions via instruction-based semantic guidance. No data filtering or extra training. [V] — [arXiv 2302.10893](https://arxiv.org/abs/2302.10893)
- **Finetuning T2I Diffusion Models for Fairness** (Shen et al., ICLR 2024).
  - A distributional alignment loss steers generated attributes toward a target distribution.
  - "Adjusted DFT" uses an adjusted gradient through sampling.
  - Gender bias drops even when fine-tuning just five soft tokens.
  - Can target non-uniform distributions (e.g. 75% young / 25% old).
  - [V] — [arXiv 2311.07604](https://arxiv.org/abs/2311.07604)

**Counterfactual data**
- **Teaching CLIP to Count** (see Q1): counterfactual captions with wrong counts used as hard negatives. [V] — [arXiv 2302.12066](https://arxiv.org/abs/2302.12066)

### Inferences
- **For I3**, Diffusion-DPO-style pairs fit naturally and need no reward model: the faithful 3D shape of a synthetic violation as winner, the model's own regressed canonical output as loser. Losers come from the model itself, which also avoids using ground truth at test time.
- **Flow-GRPO is the closest method to TRELLIS and Hunyuan3D** (both are rectified-flow or flow-matching models). A non-differentiable reward could be render-and-compare silhouette agreement with the input view, or a VLM part count on renders. This makes it an "I3+ RL" option. Cost is much higher than LoRA supervised fine-tuning; not quantified for 3D here.
- **DRaFT-K with small K** (late steps) would mostly change detail, not structure. Since structure is decided early (Q2), truncation should be at early steps, or the full chain should be used. This is an inference that conflicts with DRaFT's default and should be tested.
- **Shen et al.'s distributional loss** suggests a training target: match the rate of anomaly preservation across a set, not per-sample reconstruction.
- **Reward hacking risk** is flagged by the ReNO authors for reward fine-tuning. A silhouette-only reward could be hacked by thin or extra geometry hidden from the input view.

### Gaps
- No paper was found this session applying DPO or GRPO to image-to-3D flow models. Absence was not confirmed; a dedicated 3D search is needed (likely another researcher's scope).
- The reported counting-specific gains of DDPO and DPOK were not checked.

## Q5. Evidence of where priors win during sampling (early vs late timesteps)

### Takeaway
Several independent 2D sources agree that coarse shape, layout and object count are fixed early (roughly the first 10 to 20% of steps, though this is model- and schedule-dependent). Text or condition influence also concentrates there: the [EOS] token dominates the early stage. Negative prompts act only from the middle steps, and CFG at the very highest noise levels hurts distribution quality. Methods that work on counts and structure (Attend-and-Excite, R2F, InitNO, ReNO, noise search) all act on the initial noise or early steps. The window where the prior can override the condition is therefore early.

### Cited Findings
- Shape is reconstructed after the first few steps and details are filled in later; early generation is driven mostly by the [EOS] token. — [arXiv 2405.15330](https://arxiv.org/abs/2405.15330)
- Layout is fixed in the very first denoising stage, by coarse layers. — [arXiv 2311.11919](https://arxiv.org/abs/2311.11919) (search snippet)
- CLIP similarity of Tweedie estimates rises steeply over the first 10 to 20% of denoising, then plateaus; model-specific (2026 preprint, snippet only). — [arXiv 2609.39441](https://arxiv.org/abs/2609.39441)
- Guidance is harmful at the start, needed in the middle and unnecessary at the end, judged by FID. — [arXiv 2404.07724](https://arxiv.org/abs/2404.07724)
- Monotonically increasing CFG schedules (low early, high late) improve results. — [arXiv 2404.13040](https://arxiv.org/abs/2404.13040)
- Negative prompts take effect later than positive ones and can induce the concept if applied too early. — [arXiv 2406.02965](https://arxiv.org/abs/2406.02965)
- R2F intervenes only in early steps, with an LLM-chosen stop point, to fix rare-composition layout. — [arXiv 2410.22376](https://arxiv.org/abs/2410.22376)
- Fixing the initial noise alone (InitNO, ReNO) or searching over it (Ma et al.) is enough to fix many compositional or count errors. This implies the outcome is largely determined by the starting noise and the first steps. — [arXiv 2404.04650](https://arxiv.org/abs/2404.04650), [arXiv 2406.04312](https://arxiv.org/abs/2406.04312), [arXiv 2501.09732](https://arxiv.org/abs/2501.09732)

### Inferences
- **There is a conflict to resolve empirically.** FID-optimal guidance avoids the earliest steps, but structure is decided there. I1 should sweep interval start and end for TRELLIS's SS stage, where topology such as leg count lives in the 64^3 occupancy, separately from the SLAT stage (geometry detail and appearance). The SS stage is the likely locus of prior override for the 5-leg and missing-armrest cases.
- **For shortened legs**, a geometric-proportion anomaly rather than a topological one, the deciding window may be later. Measure it rather than assume.
- **A cheap diagnostic that transfers directly:** swap in the canonical-image condition for steps [0, k] and the anomalous one after (and the reverse). Measure PDR and violation recall vs k to locate the commitment step. This mirrors the 2D analyses above. It uses no ground truth at generation time; the canonical image is only a probe.

### Gaps
- Most timestep evidence is for U-Net latent diffusion on text. Evidence for DiT, rectified flow and image conditioning is thinner. Only the 2026 CAST snippet is model-agnostic, and it was not read in full.
- No 3D-specific measurement of the commitment timestep was found.

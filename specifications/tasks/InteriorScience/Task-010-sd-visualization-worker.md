# Task-010 — Stable Diffusion + ControlNet Visualization Worker

## Status: Not Started
## Depends On: Task-005, Task-004
## Blocked By: Task-005, Task-004

### 1. Objective
- **What:** Implement the Python-based Stable Diffusion 1.5 + ControlNet worker that generates room visualization images based on user design parameters (category, material, color, style).
- **Before:** Segmentation worker exists. No image generation capability.
- **After:** When a visualization job is dispatched, the worker loads SD 1.5 + ControlNet, generates a modified room image based on the original photo and design parameters, stores the result in R2, and reports completion.

### 2. Design Constraints
- **DC-1:** Async via BullMQ `visualization` queue.
- **DC-4:** Priority queue (paid > free). Rate limiting enforced at API level.
- **DC-10:** Every visualization stores model version. Immutable once generated.
- **TRD:** SD 1.5 + LCM scheduler (4-8 inference steps). ControlNet: canny + depth. CPU inference via diffusers + ONNX Runtime. Target: <30s per generation.
- **TRD:** Output format: WebP, max 1024px.

### 3. Detailed Design

**Python Worker Addition:** `apps/ai-worker/worker/`

**Files:**
- `visualization.py` — SD + ControlNet inference pipeline
- `prompt_builder.py` — Constructs prompts from design parameters (category, material, style)
- `controlnet_preprocessor.py` — Canny edge detection + depth estimation on input photo

**Worker Flow:**
1. Receive job: { jobId, designId, photoUrl, category, subCategory, parameters, segmentationMasks }
2. Download original photo from R2
3. Preprocess: extract canny edges + depth map from photo (for ControlNet conditioning)
4. Apply segmentation mask: isolate the region to modify (e.g., walls only, floor only)
5. Build prompt from parameters: e.g., "modern bathroom with white marble tiles, chrome fixtures, glass shower enclosure, professional interior photography, 8k"
6. Build negative prompt: "blurry, distorted, unrealistic, cartoon, low quality, watermark"
7. Run SD 1.5 + ControlNet inference (LCM scheduler, 4-8 steps, guidance_scale ~1.5)
8. Post-process: composite generated region onto original photo using segmentation mask (blend edges)
9. Compress output to WebP (quality 90, max 1024px)
10. Generate thumbnail (400px WebP)
11. Upload to R2: `visualizations/{designId}/{vizId}.webp`
12. Call NestJS API: POST /internal/jobs/:jobId/complete with { imageUrl, thumbnailUrl, modelVersion, processingTimeMs }

**Prompt Building (by category):**
- Civil: "room with {material} flooring, {color} painted walls, false ceiling with recessed lighting"
- Bathroom: "modern bathroom with {tile_pattern} tiles, {fixture_type} fixtures, {vanity_type} vanity"
- Kitchen: "kitchen with {cabinet_style} cabinets, {countertop_material} countertops, {backsplash} backsplash"
- Furnishings: "room with {furniture_style} furniture, {color_scheme} color scheme, {lighting_type} lighting"

**Model Configuration:**
- Base model: SD 1.5 (runwayml/stable-diffusion-v1-5)
- ControlNet: lllyasviel/control_v11p_sd15_canny + lllyasviel/control_v11f1p_sd15_depth
- Scheduler: LCM (Latent Consistency Model) for fast inference
- ONNX Runtime optimization for CPU
- Model version string: "sd15-lcm-cn-canny-depth-v1"

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/ai-worker/worker/visualization.py | SD + ControlNet inference | High |
| CREATE | apps/ai-worker/worker/prompt_builder.py | Prompt construction logic | Med |
| CREATE | apps/ai-worker/worker/controlnet_preprocessor.py | Canny + depth preprocessing | Med |
| MODIFY | apps/ai-worker/worker/main.py | Add visualization job processor | Med |
| MODIFY | apps/ai-worker/requirements.txt | Add diffusers, transformers, accelerate, controlnet_aux, opencv-python-headless | Low |
| MODIFY | apps/ai-worker/scripts/download_models.sh | Add SD 1.5 + ControlNet model download | Low |
| MODIFY | apps/ai-worker/Dockerfile | Add deps for diffusers pipeline | Med |

### 5. Dependency & Reference Check
- [ ] Python: diffusers, transformers, accelerate, controlnet_aux, opencv-python-headless, onnxruntime
- [ ] SD 1.5 model weights (~4GB) — download to persistent volume
- [ ] ControlNet model weights (canny + depth, ~1.5GB each)
- [ ] R2 credentials for output upload
- [ ] NestJS internal API endpoint for job completion (Task-008)
- [ ] Segmentation masks from SAM worker (Task-009) available in Segmentation table

### 6. Implementation Plan

**Step 1:** Update requirements.txt with diffusers ecosystem packages.

**Step 2:** Create prompt builder module. Maps category + sub-category + parameters to structured prompts. Includes quality boosters and negative prompts.

**Step 3:** Create ControlNet preprocessor. Applies canny edge detection and MiDaS depth estimation to input photo. Returns conditioning images for ControlNet.

**Step 4:** Create visualization module. Load SD 1.5 + ControlNet pipeline (diffusers StableDiffusionControlNetPipeline). Configure LCM scheduler. Run inference with masked inpainting (modify only selected region using segmentation mask).

**Step 5:** Implement output post-processing: composite generated region onto original, blend mask edges (Gaussian blur on mask boundary for seamless transition), compress to WebP.

**Step 6:** Upload output to R2. Report completion to NestJS API with metadata.

**Step 7:** Update main.py to process visualization queue. Handle model loading (lazy, keep loaded between jobs).

**Step 8:** Update Dockerfile and model download script.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| SD 1.5 + ControlNet exceeds CPU RAM (model + inference) | High | Use float16 precision. Load only one ControlNet at a time. Implement model offloading (sequential: load canny → infer → unload → load depth → infer). Docker memory limit of 8GB. |
| Generated images don't look realistic for interior design | High | Prompt engineering with interior design specific terms. Use high ControlNet conditioning strength (0.8-1.0) to preserve room structure. Accept quality limitation for MVP — improve with LoRA fine-tuning post-MVP. |
| LCM scheduler produces artifacts with few steps | Med | Test with 4, 6, 8 steps. Find sweet spot for quality vs speed on CPU. Allow "draft" (4 steps) and "quality" (8 steps) modes. |
| Mask compositing has visible seams | Med | Apply Gaussian blur to mask boundary (5-10px feathering). Color-match generated region to original photo (histogram matching). |

### 8. Testing Strategy
- **Unit:** Prompt builder generates appropriate prompts for each category
- **Unit:** ControlNet preprocessor produces valid canny + depth images
- **Unit:** Visualization pipeline generates image from photo + prompt + mask
- **Integration:** Dispatch visualization job → worker processes → image in R2 → Visualization record in DB
- **Edge:** Very dark room photo → generated image maintains darkness
- **Edge:** No segmentation mask provided → process entire image
- **Edge:** Worker restart mid-inference → job retried from start

### 9. Verification Criteria
- [ ] SD 1.5 + ControlNet loads on CPU without OOM
- [ ] Generated image preserves room perspective (ControlNet conditioning)
- [ ] Modified region blends seamlessly with original (mask compositing)
- [ ] Output stored in R2 as WebP (1024px max)
- [ ] Thumbnail generated (400px)
- [ ] Model version stored in Visualization record
- [ ] Processing time <30s on target hardware (6-core CPU)
- [ ] LCM scheduler with 4-8 steps produces acceptable quality
- [ ] Prompt builder produces category-appropriate prompts

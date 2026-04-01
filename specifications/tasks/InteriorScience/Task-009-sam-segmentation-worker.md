# Task-009 — SAM Segmentation Worker

## Status: Not Started
## Depends On: Task-004, Task-005
## Blocked By: Task-004, Task-005

### 1. Objective
- **What:** Implement the Python-based SAM (Segment Anything Model) worker that processes room photos to detect and segment room elements (walls, floor, ceiling, windows, doors, fixtures).
- **Before:** BullMQ queue infrastructure exists but no AI processing capability.
- **After:** When a segmentation job is dispatched, the worker loads the SAM model, processes the room photo, generates element masks with labels, stores results in the database, and notifies the client via the API callback.

### 2. Design Constraints
- **DC-1:** Async processing via BullMQ. Worker pulls jobs from `segmentation` queue.
- **DC-2:** Original photo already in R2 before segmentation starts.
- **DC-6:** If worker is offline, jobs stay queued. Non-AI features unaffected.
- **TRD:** CPU inference via ONNX Runtime. SAM ViT-B (smallest model, ~375MB).
- **TRD:** Store model version with each segmentation result (DC-10 principle).

### 3. Detailed Design

**Python Worker:** `apps/ai-worker/worker/`

**Files:**
- `main.py` — Worker entry point, connects to Redis, processes jobs
- `segmentation.py` — SAM model loading, inference, post-processing
- `config.py` — Environment configuration (Redis URL, R2 credentials, model paths)
- `r2_client.py` — Download photo from R2 for processing
- `api_client.py` — Call NestJS internal API to report job completion
- `models/` — Directory for downloaded SAM model weights

**Worker Flow:**
1. Connect to Redis, listen on `segmentation` queue
2. Receive job: { jobId, roomPhotoId, photoUrl, userId }
3. Download photo from R2 via photoUrl
4. Load SAM model (lazy load, keep in memory between jobs)
5. Run inference: generate masks for all detected elements
6. Post-process masks: classify into categories (wall, floor, ceiling, window, door, fixture, furniture) using mask position heuristics (top = ceiling, bottom = floor, large vertical = wall)
7. Encode masks as base64 PNG (one per element) or as RLE (Run-Length Encoding) for efficiency
8. Call NestJS internal API: POST /internal/jobs/:jobId/complete with { masks: [...], labels: [...], modelVersion, processingTimeMs }
9. NestJS API creates/updates Segmentation record in database

**SAM Model Setup:**
- Use `segment-anything` Python package with ONNX Runtime backend
- Model: `sam_vit_b_01ec64.pth` (ViT-B, smallest, ~375MB)
- Export to ONNX for CPU optimization
- Automatic point grid for full-image segmentation (no user clicks in this step)
- Post-processing: filter small masks (<1% of image area), merge overlapping masks

**Element Classification Heuristics:**
- Mask centroid position relative to image: top 20% → ceiling, bottom 20% → floor
- Large masks spanning image width → wall
- Rectangular masks with high aspect ratio → window/door
- Small isolated masks → fixture/furniture
- Store classification confidence score with each label

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/ai-worker/worker/segmentation.py | SAM inference logic | High |
| CREATE | apps/ai-worker/worker/r2_client.py | R2 photo download | Low |
| CREATE | apps/ai-worker/worker/api_client.py | NestJS API callback | Low |
| MODIFY | apps/ai-worker/worker/main.py | Add segmentation job processor | Med |
| MODIFY | apps/ai-worker/worker/config.py | Add model paths, API URL | Low |
| MODIFY | apps/ai-worker/requirements.txt | Add segment-anything, onnxruntime, numpy, Pillow, boto3, requests, bullmq | Low |
| MODIFY | apps/ai-worker/Dockerfile | Add model download step, ONNX deps | Med |
| CREATE | apps/ai-worker/scripts/download_models.sh | Script to download SAM weights | Low |

### 5. Dependency & Reference Check
- [ ] Python packages: segment-anything, onnxruntime, numpy, Pillow, boto3, requests, bullmq
- [ ] SAM model weights downloadable (Meta AI GitHub release)
- [ ] ONNX Runtime CPU package (not GPU)
- [ ] R2 credentials available in worker environment
- [ ] NestJS internal API endpoint available (from Task-008)
- [ ] BullMQ queue `segmentation` registered (Task-005)

### 6. Implementation Plan

**Step 1:** Update requirements.txt with all Python dependencies.

**Step 2:** Create model download script that fetches SAM ViT-B weights and exports to ONNX format.

**Step 3:** Create R2 client for downloading photos (boto3 with S3-compatible endpoint).

**Step 4:** Create segmentation module: load SAM model (lazy, singleton), run inference on image, post-process masks (filter, classify, encode).

**Step 5:** Create API client for calling NestJS internal job completion endpoint.

**Step 6:** Update main.py to process segmentation queue jobs. Implement retry logic (max 3 attempts with exponential backoff).

**Step 7:** Update Dockerfile: install system deps (libgl1 for OpenCV if needed), copy model download script, set entrypoint.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| SAM model too large for server RAM alongside other services | High | Use SAM ViT-B (smallest). Load/unload model between job batches if memory pressure detected. Docker memory limit prevents OOM killing other services. |
| Element classification heuristics inaccurate | Med | Classification is best-effort for MVP. Users can override (manual selection in frontend editor). Improve with fine-tuned classifier post-MVP. |
| CPU inference too slow (>60s per image) | Med | Use ONNX Runtime for 2-3x speedup. Resize input to 1024px before inference. Accept trade-off: accuracy vs speed. |
| Model download fails during Docker build | Low | Pre-download model to persistent volume. Don't embed in Docker image. Script checks if model exists before downloading. |

### 8. Testing Strategy
- **Unit:** Segmentation module processes sample room photo and returns masks
- **Unit:** Mask classification assigns reasonable labels to room elements
- **Integration:** Dispatch segmentation job → worker processes → results stored in DB
- **Integration:** Worker handles job failure gracefully (retries, error reporting)
- **Edge:** Very small room photo (320px) → still segments
- **Edge:** Photo with no clear room elements → returns empty/minimal masks
- **Edge:** Worker restart → model reloads, picks up queued jobs

### 9. Verification Criteria
- [ ] SAM model loads on CPU without errors
- [ ] Room photo segmented into 3+ element masks
- [ ] Elements classified with labels (wall, floor, ceiling, etc.)
- [ ] Results stored in Segmentation table with model version
- [ ] Processing time logged in AIJob record
- [ ] Job retry works on transient failures (max 3)
- [ ] Worker stays running after job completion (processes next job)
- [ ] Model loaded once and reused across jobs (not reloaded per job)

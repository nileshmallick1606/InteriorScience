# Task-004 — File Storage Service (R2 + Upload Pipeline)

## Status: Not Started
## Depends On: Task-001, Task-002, Task-005
## Blocked By: Task-001, Task-002, Task-005

### 1. Objective
- **What:** Implement file storage service with Cloudflare R2 integration, EXIF stripping, image compression, magic byte validation, thumbnail generation, and resumable uploads via tus protocol.
- **Before:** No file handling capability.
- **After:** Complete upload pipeline: client uploads photo → tus server handles chunked/resumable transfer → EXIF stripped → magic bytes validated → compressed to WebP → thumbnail generated → stored in R2 → URL returned. RoomPhoto record created in database.

### 2. Design Constraints
- **DC-2:** Original photos must be stored in R2 immediately upon upload, before any AI processing.
- **DC-3:** File uploads must support resumable/chunked upload protocol. Client must retain local copy until server confirmation.
- **DC-5:** All uploaded images must have EXIF data stripped before storage. File type validation must check magic bytes, not just extension.
- **TRD:** Support JPEG/PNG up to 20MB. Output WebP format. Max resolution 2048px on longest edge.
- **TRD:** 50 uploads/day per user rate limit.

### 3. Detailed Design

**NestJS Module:** `apps/api/src/modules/storage/`

**Files:**
- `storage.module.ts` — Module with R2 client provider
- `storage.service.ts` — R2 operations (upload, download, delete, generateSignedUrl)
- `upload.controller.ts` — tus upload endpoint + direct upload fallback
- `upload.service.ts` — Upload processing pipeline (validate → strip EXIF → compress → thumbnail → store)
- `image-processor.service.ts` — Sharp-based image processing (resize, compress, WebP convert, thumbnail, EXIF strip)
- `validators/file-validator.ts` — Magic byte validation, MIME type check, size limit
- `dto/upload-complete.dto.ts` — Response DTO with URLs

**Upload Pipeline:**
1. Client initiates tus upload (chunked, resumable)
2. Server receives chunks → assembles file in temp storage
3. On completion: validate magic bytes (JPEG: FF D8 FF, PNG: 89 50 4E 47)
4. Strip EXIF data (Sharp — removeMetadata)
5. Compress: resize to max 2048px, convert to WebP (quality 85)
6. Generate thumbnail: 400px wide, WebP (quality 70)
7. Upload to R2: original (processed WebP) + thumbnail
8. Create RoomPhoto record in database
9. Return { originalUrl, thumbnailUrl, id }
10. Delete temp file
11. **Auto-trigger segmentation:** Dispatch segmentation job to BullMQ `segmentation` queue via QueueService. Pass: { roomPhotoId, photoUrl: originalUrl, userId }. This eliminates the need for a separate segmentation trigger endpoint — segmentation starts automatically after every successful upload.

**R2 Client:**
- Use @aws-sdk/client-s3 (S3-compatible API)
- Bucket structure: `photos/{userId}/{projectId}/{roomId}/{photoId}.webp`
- Thumbnails: `thumbnails/{userId}/{projectId}/{roomId}/{photoId}.webp`
- Config: R2_ACCOUNT_ID, R2_ACCESS_KEY, R2_SECRET_KEY, R2_BUCKET_NAME

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/storage/storage.module.ts | Storage module | Low |
| CREATE | apps/api/src/modules/storage/storage.service.ts | R2 client operations | Med |
| CREATE | apps/api/src/modules/storage/upload.controller.ts | Upload endpoints | Med |
| CREATE | apps/api/src/modules/storage/upload.service.ts | Upload processing pipeline | High |
| CREATE | apps/api/src/modules/storage/image-processor.service.ts | Image manipulation | Med |
| CREATE | apps/api/src/modules/storage/validators/file-validator.ts | Magic byte validation | Low |
| CREATE | apps/api/src/modules/storage/dto/upload-complete.dto.ts | Response DTO | Low |
| MODIFY | apps/api/src/app.module.ts | Import StorageModule | Low |
| MODIFY | apps/api/package.json | Add @aws-sdk/client-s3, sharp, tus-node-server, file-type | Low |
| MODIFY | .env.example | Add R2 config variables | Low |

### 5. Dependency & Reference Check
- [ ] @aws-sdk/client-s3 installed
- [ ] sharp installed (native dependency — verify Docker build)
- [ ] @tus/server and @tus/file-store installed
- [ ] file-type package installed (magic byte detection)
- [ ] R2 credentials in .env
- [ ] RoomPhoto Prisma model available (Task-002)
- [ ] QueueService available (Task-005) for auto-triggering segmentation after upload

### 6. Implementation Plan

**Step 1:** Install dependencies and configure R2 environment variables.

**Step 2:** Create storage service with R2 client (S3Client from @aws-sdk). Methods: uploadFile(buffer, key), deleteFile(key), getSignedUrl(key, expiresIn).

**Step 3:** Create image processor service using Sharp. Methods: processUpload(buffer) returning { processed: Buffer, thumbnail: Buffer, metadata: { width, height, size } }. Strips EXIF, resizes to 2048px max, converts to WebP, generates 400px thumbnail.

**Step 4:** Create file validator. Check magic bytes for JPEG/PNG. Validate file size <=20MB. Reject anything else.

**Step 5:** Create upload service that orchestrates the pipeline: validate → process → upload to R2 → create RoomPhoto record → return URLs.

**Step 6:** Create upload controller with tus endpoint (POST /uploads) and completion webhook. Add rate limiting (50/day per user). Add JwtAuthGuard.

**Step 7:** Register module and add R2 config to ConfigModule validation schema.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Sharp native dependency fails in Docker | Med | Use sharp's Docker-compatible install. Test in Docker build early. |
| R2 free tier (10GB) exceeded | Med | Compress aggressively (WebP quality 85, max 2048px). Monitor storage via R2 dashboard. Alert at 8GB. |
| tus upload temp files consume disk space | Med | Clean up temp files after processing. Set tus expiration to 24h. Cron job to clean stale uploads. |
| Large file upload OOM on single server | Low | tus chunked upload limits memory usage. Process one chunk at a time. |

### 8. Testing Strategy
- **Unit:** Image processor correctly strips EXIF, resizes, generates thumbnail
- **Unit:** File validator accepts JPEG/PNG, rejects GIF/PDF/exe
- **Unit:** Magic byte validation catches renamed files (exe → .jpg)
- **Integration:** Upload JPEG → receive WebP URL from R2
- **Integration:** Upload PNG → same pipeline
- **Integration:** Resumable upload: start, interrupt, resume, complete
- **Edge:** Upload >20MB → 413 rejection
- **Edge:** Upload non-image with .jpg extension → 415 rejection
- **Edge:** 51st upload in a day → 429 rate limit

### 9. Verification Criteria
- [ ] JPEG upload processed and stored in R2 as WebP
- [ ] PNG upload processed and stored in R2 as WebP
- [ ] EXIF data stripped (verify with exiftool or similar)
- [ ] Thumbnail generated at 400px width
- [ ] Magic byte validation rejects non-images
- [ ] File size limit (20MB) enforced
- [ ] tus resumable upload works (interrupt + resume)
- [ ] RoomPhoto database record created with URLs
- [ ] Rate limiting: 50 uploads/day per user
- [ ] R2 bucket structure matches spec

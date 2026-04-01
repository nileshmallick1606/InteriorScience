# Task-014 — Photo Capture & Upload UI

## Status: Not Started
## Depends On: Task-004, Task-012, Task-013
## Blocked By: Task-004, Task-012, Task-013

### 1. Objective
- **What:** Implement camera capture and gallery upload interface with progress indicator, resumable upload client (tus), image preview, and photo management within rooms.
- **Before:** Storage service (backend) handles uploads but no frontend capture/upload UI.
- **After:** Users can capture room photos using phone camera or upload from gallery, see upload progress with pause/resume, preview photos, and manage photos within rooms (delete, reorder).

### 2. Design Constraints
- **DC-3:** Client must retain local copy until server sends explicit confirmation. Resumable upload via tus.
- **DC-5:** EXIF stripping happens server-side (already in Task-004). Client shows camera viewfinder.
- **DC-13:** Camera API and tus client loaded dynamically (not in initial bundle).
- **PRD:** Support JPEG/PNG up to 20MB. Camera via Web Camera API (getUserMedia).

### 3. Detailed Design

**Pages:**
- `(main)/capture/page.tsx` — Camera capture screen (accessed via center "+" tab)
- Photo upload integrated into room detail page (Task-013)

**Components:**
- `components/capture/camera-viewfinder.tsx` — Full-screen camera with capture button, flash toggle, switch camera, gallery button. Uses navigator.mediaDevices.getUserMedia.
- `components/capture/photo-guide-overlay.tsx` — **Smart capture guidance overlay** on camera viewfinder:
  - Room corner alignment guides (rule-of-thirds grid, perspective vanishing-point lines)
  - Real-time tips via accelerometer + ambient light: "Hold phone level", "Move back to capture more", "Turn on lights for better results"
  - Room type-specific hints: Bathroom → "Capture full wall with fixtures", Kitchen → "Include countertop and cabinets"
- `components/capture/photo-preview.tsx` — Post-capture preview with "Use Photo" / "Retake" buttons
- `components/capture/photo-quality-score.tsx` — After capture, show quick quality score (1-5 stars) based on resolution, brightness, blur detection (client-side Canvas analysis). If low: "This photo may produce lower quality results. Retake?"
- `components/capture/upload-progress.tsx` — Progress bar with pause/resume/cancel, file name, percentage
- `components/capture/gallery-picker.tsx` — File input styled as gallery button, accepts image/*
- `components/capture/room-selector.tsx` — After capture: select project + room to associate photo with

**tus Upload Client:**
- `lib/tus-upload.ts` — Wrapper around tus-js-client
- Resumable upload to POST /uploads (tus endpoint)
- Chunk size: 1MB
- On complete: receive photo ID and URLs from server
- Retry on network failure (3 attempts)
- Client stores photo in IndexedDB until server confirmation (DC-3)

**Upload Flow:**
1. User captures photo or picks from gallery
2. Show preview → "Use Photo"
3. If accessed from room: auto-associate. If from capture tab: show room selector.
4. Start tus upload with progress indicator
5. Store original in IndexedDB as backup (DC-3)
6. On server confirmation: delete from IndexedDB, show in room gallery
7. Segmentation auto-triggered by backend on upload completion (handled in Task-004 upload pipeline Step 11 — no frontend action needed)

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(main)/capture/page.tsx | Camera capture page | Med |
| CREATE | apps/web/src/components/capture/camera-viewfinder.tsx | Camera component | High |
| CREATE | apps/web/src/components/capture/photo-preview.tsx | Photo preview | Low |
| CREATE | apps/web/src/components/capture/upload-progress.tsx | Upload progress | Med |
| CREATE | apps/web/src/components/capture/gallery-picker.tsx | Gallery upload | Low |
| CREATE | apps/web/src/components/capture/room-selector.tsx | Room association | Low |
| CREATE | apps/web/src/lib/tus-upload.ts | tus client wrapper | Med |
| CREATE | apps/web/src/lib/indexeddb.ts | IndexedDB helper for photo backup | Med |
| MODIFY | apps/web/src/app/(main)/projects/[id]/rooms/[roomId]/page.tsx | Add upload button to room | Low |
| MODIFY | apps/web/package.json | Add tus-js-client, idb | Low |

### 5. Dependency & Reference Check
- [ ] tus-js-client installed
- [ ] idb (IndexedDB wrapper) installed
- [ ] Upload API (tus endpoint) from Task-004
- [ ] Room detail page from Task-013
- [ ] Camera API (getUserMedia) available in target browsers

### 6. Implementation Plan

**Step 1:** Create tus upload wrapper with progress, pause/resume, retry.

**Step 2:** Create IndexedDB helper for photo backup storage.

**Step 3:** Create camera viewfinder component (dynamic import for bundle size). Handle permissions, camera selection (front/back), capture.

**Step 4:** Create photo preview with use/retake flow.

**Step 5:** Create upload progress component with pause/resume/cancel controls.

**Step 6:** Create room selector for associating photos from capture tab.

**Step 7:** Create capture page that orchestrates the flow: camera → preview → room select → upload.

**Step 8:** Add upload button to room detail page (gallery picker + direct upload).

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Camera permission denied on first use | Med | Show permission explanation screen before requesting. Handle denial gracefully — show gallery upload as alternative. |
| getUserMedia not available on some browsers | Low | All target browsers support it. Feature detection with fallback to file input. |
| IndexedDB storage limit on mobile | Low | Only store current photo (not historical). Delete after server confirmation. |

### 8. Testing Strategy
- **Integration:** Capture photo → preview → select room → upload → see in room gallery
- **Integration:** Gallery upload → progress → completion → photo in room
- **Integration:** Pause upload → resume → completion
- **Edge:** Camera permission denied → show gallery upload option
- **Edge:** Network loss during upload → tus resumes on reconnect
- **Edge:** Close app during upload → IndexedDB backup preserved, upload resumable

### 9. Verification Criteria
- [ ] Camera viewfinder opens with capture button
- [ ] Photo captured and preview shown
- [ ] Gallery upload via file picker works
- [ ] tus upload shows progress percentage
- [ ] Pause/resume upload functional
- [ ] Photo backed up in IndexedDB until server confirmation
- [ ] Room selector associates photo with correct room
- [ ] Uploaded photo appears in room photo gallery
- [ ] Segmentation triggered after successful upload

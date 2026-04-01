# Task-008 — Design, Visualization & Comment API

## Status: Not Started
## Depends On: Task-003, Task-004, Task-005
## Blocked By: Task-003, Task-004, Task-005

### 1. Objective
- **What:** Implement Design CRUD (per room, per category), Visualization record management, canvas state persistence, design versioning, template CRUD, and comment system.
- **Before:** Projects and rooms can be created but no design/visualization data model API exists.
- **After:** Users can create designs per room/category, save Fabric.js canvas state, trigger AI visualization jobs (via queue), view visualization results, browse/create templates, and add comments to designs.

### 2. Design Constraints
- **DC-10:** Every visualization must store model version. Visualizations are immutable — new generations create new records.
- **DC-11:** Fabric.js canvas state must be serialized to JSON and stored in database. Users must resume editing exactly where they left off.
- **DC-1:** AI visualization requests dispatched via BullMQ queue (never synchronous).
- **DC-4:** Rate limiting on AI generation (10/day free, 100/day pro). Priority queue.

### 3. Detailed Design

**NestJS Module:** `apps/api/src/modules/design/`

**Endpoints — Designs:**
- `POST /projects/:projectId/rooms/:roomId/designs` — Create design (category, name)
- `GET /projects/:projectId/rooms/:roomId/designs` — List designs for room
- `GET /designs/:id` — Design detail with canvas state + visualizations
- `PATCH /designs/:id` — Update design metadata
- `PUT /designs/:id/canvas` — Save canvas state (Fabric.js JSON)
- `DELETE /designs/:id` — Soft-delete design
- `POST /designs/:id/versions` — Create version snapshot of current canvas state
- `GET /designs/:id/versions` — List version history

**Endpoints — Visualizations:**
- `POST /designs/:id/visualize` — Trigger AI visualization (dispatches to queue)
- `GET /designs/:id/visualizations` — List all visualizations for design
- `GET /visualizations/:id` — Single visualization detail

**Endpoints — Templates:**
- `GET /templates` — List templates (filter by roomType, category, tags)
- `GET /templates/:id` — Template detail
- `POST /templates` — Create template (architect/admin only)
- `POST /designs/:id/apply-template/:templateId` — Apply template to design

**Endpoints — Comments:**
- `POST /projects/:projectId/comments` — Add comment (optionally linked to room/design/visualization)
- `GET /projects/:projectId/comments` — List comments for project (filterable by room/design)
- `DELETE /comments/:id` — Delete own comment

**Canvas State Persistence:**
- Fabric.js serializes canvas to JSON via `canvas.toJSON()`
- Stored in Design.canvasState (JSONB column)
- PUT /designs/:id/canvas accepts full canvas JSON
- Auto-save: frontend calls this every 30 seconds during editing

**AI Visualization Flow:**
1. POST /designs/:id/visualize
2. Service checks rate limit (10/day free)
3. Creates AIJob record (status: QUEUED)
4. Dispatches to BullMQ visualization queue with priority
5. Returns jobId to client
6. Client subscribes to WebSocket for job:status updates
7. When worker completes: creates Visualization record, emits job:completed

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/design/design.module.ts | Design module | Low |
| CREATE | apps/api/src/modules/design/design.controller.ts | Design endpoints | Med |
| CREATE | apps/api/src/modules/design/design.service.ts | Design business logic | Med |
| CREATE | apps/api/src/modules/design/visualization.controller.ts | Visualization endpoints | Med |
| CREATE | apps/api/src/modules/design/visualization.service.ts | Visualization + AI dispatch | High |
| CREATE | apps/api/src/modules/design/template.controller.ts | Template endpoints | Low |
| CREATE | apps/api/src/modules/design/template.service.ts | Template CRUD | Low |
| CREATE | apps/api/src/modules/design/comment.controller.ts | Comment endpoints | Low |
| CREATE | apps/api/src/modules/design/comment.service.ts | Comment CRUD | Low |
| CREATE | apps/api/src/modules/design/dto/*.ts | All DTOs (8+ files) | Low |
| MODIFY | apps/api/src/app.module.ts | Import DesignModule | Low |

### 5. Dependency & Reference Check
- [ ] Queue service from Task-005 (dispatchVisualization)
- [ ] WebSocket service from Task-005 (job status notifications)
- [ ] Storage service from Task-004 (visualization image URLs)
- [ ] Auth guards from Task-003
- [ ] Design, Visualization, DesignVersion, Template, Comment, AIJob Prisma models from Task-002

### 6. Implementation Plan

**Step 1:** Create DTOs for all design, visualization, template, and comment operations.

**Step 2:** Create design service with CRUD + canvas state persistence. Auto-create initial RoomBudget entries when first design is created for a room/category combination. Version snapshot creation: use `SELECT MAX(version_number) + 1 FROM design_version WHERE design_id = $1` within a Prisma `$transaction` (serializable isolation) to prevent race conditions on concurrent version creation.

**Step 3:** Create visualization service. On visualize request: check rate limit → create AIJob → dispatch to queue → return jobId. Handle job completion callback (called by worker via internal API): create Visualization record, update AIJob status.

**Step 4:** Create template service. List with filters (roomType, category, tags). Apply template = copy template's canvasState to design's canvasState.

**Step 5:** Create comment service. Comments scoped to project, optionally linked to room/design/visualization. Only comment owner or project owner can delete.

**Step 6:** Create controllers with all endpoints, appropriate guards.

**Step 7:** Create internal endpoint for AI worker to report job completion: POST /internal/jobs/:id/complete.
- **Authentication:** `InternalApiGuard` that validates `X-Internal-Secret` header against `INTERNAL_API_SECRET` env var (not JWT — worker doesn't have user context).
- Create `apps/api/src/common/guards/internal-api.guard.ts` — reads header, compares against ConfigService.get('INTERNAL_API_SECRET'), returns 403 if mismatch.
- Add `INTERNAL_API_SECRET` to `.env.example` (random 64-char string).
- AI worker (Python) sends this header via `api_client.py` from its own `INTERNAL_API_SECRET` env var.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Canvas state JSON too large (complex designs) | Med | Set max canvas state size to 5MB. Compress with zlib before storage if >1MB. Monitor average sizes. |
| Rate limit bypass via multiple accounts | Low | Rate limit by user account. IP-based supplementary limit for suspicious patterns. |
| Job completion callback lost (worker crashes after processing) | Med | BullMQ handles this — job stays in active state, times out, auto-retries (max 3 per DC-1/E1). |

### 8. Testing Strategy
- **Integration:** Create design → save canvas → retrieve canvas (exact match)
- **Integration:** Trigger visualization → job dispatched to queue → job completed → visualization record created
- **Integration:** Template CRUD and apply-to-design flow
- **Integration:** Comment CRUD with project/room/design scoping
- **Edge:** 11th visualization in a day (free tier) → 429
- **Edge:** Save canvas state > 5MB → 413
- **Edge:** Apply template to design → canvas state overwritten

### 9. Verification Criteria
- [ ] Design CRUD with category and room association
- [ ] Canvas state save/load round-trip preserves exact JSON
- [ ] Version snapshot creation and retrieval
- [ ] AI visualization dispatch creates AIJob and queue entry
- [ ] Rate limiting on visualization generation (10/day free)
- [ ] Template CRUD with filters (roomType, category)
- [ ] Apply template copies canvas state to design
- [ ] Comment CRUD with project scoping
- [ ] Internal job completion endpoint updates records
- [ ] Visualization records immutable (DC-10)

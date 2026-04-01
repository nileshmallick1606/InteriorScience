# Task-007 — Project & Room API

## Status: Not Started
## Depends On: Task-003, Task-004
## Blocked By: Task-003, Task-004

### 1. Objective
- **What:** Implement Project CRUD (create, read, update, delete), Room CRUD, project member management, project locking, budget models, and room photo association.
- **Before:** Auth and storage modules exist but no domain API for managing renovation projects.
- **After:** Full project lifecycle: create project → add members → add rooms with types → associate photos → set budgets → lock/unlock for editing. Scoped by user/org via RLS.

### 2. Design Constraints
- **DC-8:** MVP must implement project-level locking when a user is actively editing. Lock auto-releases after 5 minutes of inactivity.
- **DC-7:** Project deletion cascades to rooms, photos, designs, visualizations, comments.
- **DC-9:** All queries scoped by user_id/org_id (RLS from Task-006).
- Free tier: max 3 projects. Pro/Architect: unlimited.

### 3. Detailed Design

**NestJS Module:** `apps/api/src/modules/project/`

**Endpoints:**
- `POST /projects` — Create project (name, description, budget, timeline)
- `GET /projects` — List user's projects (paginated, with status filter)
- `GET /projects/:id` — Project detail with rooms, members, budget summary
- `PATCH /projects/:id` — Update project metadata
- `DELETE /projects/:id` — Soft-delete project
- `POST /projects/:id/members` — Add member (email + role)
- `DELETE /projects/:id/members/:userId` — Remove member
- `POST /projects/:id/lock` — Acquire edit lock
- `DELETE /projects/:id/lock` — Release edit lock
- `POST /projects/:id/rooms` — Add room to project
- `GET /projects/:id/rooms` — List rooms in project
- `GET /projects/:id/rooms/:roomId` — Room detail with photos
- `PATCH /projects/:id/rooms/:roomId` — Update room
- `DELETE /projects/:id/rooms/:roomId` — Delete room
- `POST /projects/:id/rooms/:roomId/photos` — Associate uploaded photo with room
- `DELETE /projects/:id/rooms/:roomId/photos/:photoId` — Remove photo from room
- `GET /projects/:id/budget` — Budget summary (per room, per category, totals)
- `PATCH /projects/:id/rooms/:roomId/budget` — Update room budget by category
- `GET /projects/:id/share-image` — **Public endpoint (no auth)** — generates and returns before/after composite image for OG meta tags / social sharing previews. Uses Sharp to composite original + visualization with watermark. Cached in R2 at `share-cards/{projectId}/{hash}.webp`. Regenerated if visualizations change. Called by WhatsApp/social crawlers when share link is pasted.

**Project Locking:**
- `lock` acquires: set lockedBy = userId, lockedAt = now
- Lock valid for 5 minutes. Auto-release: check lockedAt age on every lock check.
- If locked by another user: return 423 Locked with locker info.
- WebSocket notification on lock/unlock (via WebSocket service from Task-005).

**Budget Model:**
- RoomBudget entries per category (Civil, Furnishings, Bathroom, Kitchen, Electrical, Other)
- Each has estimatedAmount and actualAmount
- Project budget = sum of all RoomBudgets
- API returns: { totalEstimated, totalActual, byRoom: [...], byCategory: [...] }

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/project/project.module.ts | Project module | Low |
| CREATE | apps/api/src/modules/project/project.controller.ts | Project endpoints | Med |
| CREATE | apps/api/src/modules/project/project.service.ts | Project business logic | Med |
| CREATE | apps/api/src/modules/project/room.controller.ts | Room endpoints | Med |
| CREATE | apps/api/src/modules/project/room.service.ts | Room business logic | Med |
| CREATE | apps/api/src/modules/project/budget.service.ts | Budget calculations | Low |
| CREATE | apps/api/src/modules/project/project-lock.service.ts | Locking logic | Med |
| CREATE | apps/api/src/modules/project/dto/*.ts | All DTOs (6+ files) | Low |
| CREATE | apps/api/src/modules/project/guards/project-member.guard.ts | Project membership check | Med |
| MODIFY | apps/api/src/app.module.ts | Import ProjectModule | Low |

### 5. Dependency & Reference Check
- [ ] Auth guards from Task-003
- [ ] Storage service from Task-004 (for photo deletion)
- [ ] WebSocket service from Task-005 (for lock notifications)
- [ ] Project, Room, RoomPhoto, ProjectMember, RoomBudget, ShareLink Prisma models from Task-002

### 6. Implementation Plan

**Step 1:** Create DTOs for all operations with class-validator decorators.

**Step 2:** Create project service with CRUD operations. Enforce free-tier 3-project limit. On create: add creator as OWNER.

**Step 3:** Create room service with CRUD. Link to project. Handle room types (RoomType enum). Sort order management.

**Step 4:** Create project lock service. Acquire/release/check lock. Auto-expire after 5 minutes. Emit WebSocket events.

**Step 5:** Create budget service. Calculate totals per project, per room, per category. CRUD for RoomBudget entries.

**Step 6:** Create project member guard (checks ProjectMember table for minimum required role).

**Step 7:** Create controllers with all endpoints. Apply appropriate guards.

**Step 8:** Register module.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Project lock race condition (two users lock simultaneously) | Med | Use PostgreSQL advisory locks or UPDATE ... WHERE lockedBy IS NULL for atomic lock acquisition. |
| Free-tier project limit bypass via API manipulation | Low | Enforce limit in service layer (count user's non-deleted projects). |
| Budget calculation precision with floating point | Low | Store amounts as integers (cents/paise). Divide by 100 for display. |

### 8. Testing Strategy
- **Integration:** Full project lifecycle: create → add rooms → add photos → set budget → delete
- **Integration:** Member management: invite, role check, remove
- **Integration:** Project locking: acquire, check, auto-release after 5 min
- **Integration:** Budget calculations match expected totals
- **Edge:** Free user creates 4th project → 403
- **Edge:** Non-member accesses project → 404 (RLS)
- **Edge:** Lock expired → next user can acquire

### 9. Verification Criteria
- [ ] Full CRUD for projects and rooms
- [ ] Project member management (add, remove, role-based access)
- [ ] Project locking with 5-minute auto-release
- [ ] Budget tracking per room per category
- [ ] Free-tier 3-project limit enforced
- [ ] Photo association with rooms
- [ ] Soft-delete cascades correctly
- [ ] Pagination on project list
- [ ] ShareLink generation for project sharing

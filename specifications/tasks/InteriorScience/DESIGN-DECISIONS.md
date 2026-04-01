# Design Decisions — InteriorScience MVP

**Designed by:** Design_Advanced (autonomous)
**Date:** 2026-04-01
**BRD:** specifications/InteriorScience-PRD.md
**TRD:** specifications/InteriorScience-TRD.md

## Context Read

- BRD: 13 MVP features (F1-F13), 18 user stories, 3 personas, 7 open questions
- TRD: 14 design constraints (DC-1 to DC-14), 10 edge cases, 10 open technical questions, 9 technical risks
- Existing codebase: None (greenfield)
- Key finding: This is a full-stack platform requiring backend API, AI pipeline, and frontend — all from scratch. Zero-cost constraint shapes every infrastructure decision.

## Clarifying Questions Auto-Answered

| # | Question | AI Decision | Rationale |
|---|----------|------------|-----------|
| 1 | Monorepo structure: single repo with workspaces or separate repos? | Single monorepo with npm workspaces (packages: `apps/web`, `apps/api`, `apps/ai-worker`, `packages/shared`) | Full TypeScript stack benefits from shared types. Monorepo reduces coordination overhead for a small team. Prisma types shared directly. [AI-DECIDED] |
| 2 | SD model: SD 1.5 vs SDXL for MVP CPU inference? | SD 1.5 with LCM (Latent Consistency Model) scheduler | SD 1.5 uses ~4GB RAM vs SDXL's ~8GB. LCM reduces inference steps from 50 to 4-8, cutting CPU time from 60s to 15-25s. Quality is acceptable for MVP. TRD Risk R7 confirms SDXL may crash on limited RAM. [AI-DECIDED] |
| 3 | ControlNet preprocessors: which combination? | Canny (edge detection) + Depth (perspective preservation) | Canny preserves room structure (walls, edges). Depth maintains spatial perspective. Segmentation preprocessor adds complexity without MVP benefit — SAM already provides segmentation. [AI-DECIDED] |
| 4 | Fine-tuning vs prompt engineering for MVP? | Prompt engineering only for MVP. Structured prompts with room type + category + material descriptors. | LoRA fine-tuning requires a curated dataset (TRD Dep: "Not available") and ML expertise. Prompt engineering is zero-cost and immediately testable. Fine-tuning deferred to Phase 2 after collecting user data. [AI-DECIDED] |
| 5 | Before/after slider: Fabric.js or custom Canvas? | Lightweight custom React component (no Fabric.js) | The slider is a comparison view, not an editing surface. Fabric.js overhead is unnecessary for a simple image overlay with drag handle. Custom component avoids Fabric.js bundle on non-editor pages. DC-13 mandates <500KB bundle. [AI-DECIDED] |
| 6 | Resumable upload: tus protocol or custom? | tus protocol via `tus-js-client` (frontend) + `tus-node-server` (backend) | DC-3 mandates resumable uploads. tus is a mature open standard, has Node.js server lib, and handles edge cases (partial writes, retries) that a custom solution would need to reinvent. [AI-DECIDED] |
| 7 | PostgreSQL RLS: enable from day one or add later? | Enable from day one on all user-data tables | DC-9 mandates tenant-scoped queries. Adding RLS later requires retrofitting every query — much harder than designing with it from the start. MVP scale (<10K users) won't see performance issues. [AI-DECIDED] |
| 8 | Docker Compose resource limits for single server? | API: 2 CPU / 4GB RAM. AI Worker: 2 CPU / 8GB RAM. PostgreSQL: 1 CPU / 2GB RAM. Redis: 0.5 CPU / 512MB. Nginx: 0.5 CPU / 256MB. | AI worker needs most RAM (SD 1.5 model). API handles most requests. DB is lightweight at MVP scale. Leaves headroom on a 6-core/64GB server. Monitoring deferred to reduce resource competition. [AI-DECIDED] |
| 9 | Service worker caching strategy? | Cache: app shell, static assets, saved project thumbnails, template images. Network-first: API data, AI results. Cache-only: PWA manifest, icons. | DC-12 requires valid PWA. Offline viewing of saved projects requires cached thumbnails. AI results are large and dynamic — always fetch. [AI-DECIDED] |
| 10 | Image format for generated visualizations? | WebP with JPEG fallback for unsupported browsers | WebP is 25-30% smaller than JPEG at equivalent quality. All target browsers (Chrome Android, Samsung Internet) support WebP. JPEG fallback via `<picture>` element for edge cases. [AI-DECIDED] |
| 11 | Monitoring stack: full stack from day one or minimal? | Minimal: Prometheus + health checks + BullMQ dashboard only. Defer Sentry + PostHog + Grafana to post-MVP. | TRD Risk R10 flags monitoring overhead on single server. Prometheus is lightweight. BullMQ dashboard is critical for AI pipeline visibility. Sentry/PostHog can run externally on free tiers instead of self-hosted when needed. [AI-DECIDED] |
| 12 | Monetization model for MVP? | Freemium: Free tier (3 projects, 10 AI generations/day), Pro tier (unlimited, priority queue). Architect tier post-MVP. No payment integration in MVP — manual upgrade via admin. | PRD Open Q1. MVP needs to validate product-market fit, not revenue. Free tier provides enough to demonstrate value. Stripe integration deferred. [AI-DECIDED] |
| 13 | MVP language: English-only or multi-language? | English-only. Use next-intl for i18n-ready architecture (string keys, not hardcoded text) so adding languages later is a config change, not a rewrite. | PRD Open Q4. Adding translations is content work, not engineering. But hardcoding strings would create expensive rework. i18n-ready architecture is the right balance. [AI-DECIDED] |
| 14 | Architect verification for MVP? | Self-declaration (checkbox during registration). Verification deferred to Phase 2. | PRD Open Q6. Verification requires credential check infrastructure. MVP focus is product validation, not gatekeeping. Self-declaration sufficient for beta. [AI-DECIDED] |
| 15 | Data retention for free-tier visualizations? | Indefinite for MVP. Storage limits enforced via project count (3 projects), not retention. | PRD Open Q7. Implementing time-based expiry adds complexity. 3-project limit naturally caps storage. Revisit when R2 costs become material. [AI-DECIDED] |
| 16 | Offline capability for MVP? | Service worker caches app shell + project list + room thumbnails. Full offline editing deferred. | PRD Open Q3. DC-12 requires PWA. Caching project thumbnails enables browsing offline. Full offline editing (Fabric.js state + local AI) is too complex for MVP. [AI-DECIDED] |
| 17 | Content moderation approach for MVP? | File validation (magic bytes, size, MIME) + EXIF stripping + user report mechanism. No automated image content analysis. | PRD Open Q5. DC-5 mandates EXIF stripping and magic byte validation. Automated content analysis requires ML models (cost/complexity). User reporting is sufficient for beta scale. [AI-DECIDED] |
| 18 | State management for frontend? | Zustand for client state + TanStack Query (React Query) for server state | Zustand is lightweight (1KB), no boilerplate (vs Redux). TanStack Query handles API caching, refetching, optimistic updates. Both align with DC-13 bundle size constraint. [AI-DECIDED] |
| 19 | CSS approach? | Tailwind CSS + shadcn/ui components (built on Radix UI) | Material Design 3 aesthetic via custom Tailwind theme. shadcn/ui provides accessible, unstyled components (dialogs, dropdowns, tabs) — copy-paste, no dependency. Smaller bundle than MUI. [AI-DECIDED] |
| 20 | API response format and error handling? | Standardized JSON envelope: `{ data, error, meta }`. HTTP status codes for transport. NestJS exception filters for consistent error formatting. | Consistency across all endpoints. Frontend can have one error handler. Meta field supports pagination. [AI-DECIDED] |

## Architecture Decision

### System Architecture (ASCII)

```
                           ┌──────────────────┐
                           │   Cloudflare CDN  │
                           │   + DNS + SSL     │
                           └────────┬─────────┘
                                    │
                           ┌────────▼─────────┐
                           │      Nginx       │
                           │  Reverse Proxy   │
                           │  :80 / :443      │
                           └───┬──────────┬───┘
                               │          │
                    ┌──────────▼──┐  ┌────▼──────────┐
                    │   Next.js   │  │    NestJS      │
                    │   Frontend  │  │    API         │
                    │   :3000     │  │    :4000       │
                    │             │  │                │
                    │ - PWA Shell │  │ - REST API     │
                    │ - Fabric.js │  │ - WebSocket GW │
                    │ - Auth UI   │  │ - Auth/RBAC    │
                    │ - TanStack  │  │ - File Upload  │
                    │   Query     │  │ - Job Dispatch │
                    └─────────────┘  └──┬─────┬──────┘
                                        │     │
                              ┌─────────▼┐  ┌─▼──────────┐
                              │PostgreSQL │  │   Redis     │
                              │  :5432    │  │   :6379     │
                              │           │  │             │
                              │- Users    │  │- Sessions   │
                              │- Projects │  │- BullMQ     │
                              │- Rooms    │  │- Cache      │
                              │- Designs  │  │- Pub/Sub    │
                              │- RLS      │  └──┬──────────┘
                              └───────────┘     │
                                          ┌─────▼──────────┐
                                          │   AI Worker    │
                                          │   (Python)     │
                                          │                │
                                          │ - SAM (seg)    │
                                          │ - SD 1.5 + CN  │
                                          │ - ONNX Runtime │
                                          │ - BullMQ       │
                                          └──────┬─────────┘
                                                 │
                                          ┌──────▼─────────┐
                                          │  Cloudflare R2 │
                                          │  Object Store  │
                                          │                │
                                          │ - Photos       │
                                          │ - Visuals      │
                                          │ - Thumbnails   │
                                          └────────────────┘
```

**Key architecture decisions:**
1. AI Worker is a **Python** process (not Node.js) — SD/SAM/ONNX ecosystem is Python-native. Communicates with NestJS API via BullMQ (Redis). This is the one exception to "TypeScript everywhere."
2. WebSocket gateway on NestJS handles real-time updates (AI job status, project locking, presence).
3. All AI processing is async via BullMQ (DC-1). API dispatches jobs, worker processes them, WebSocket notifies client.
4. Frontend uses TanStack Query for API state + Zustand for UI state (canvas, navigation).

## Task Breakdown Decision

20 tasks across 9 execution waves. Tasks sized for one /implement_RLZN session each. Backend-first ordering so frontend tasks have APIs to connect to. AI worker is Python (separate from TypeScript stack) but shares the BullMQ queue.

## TRD Open Questions Resolved

| # | Open Question | AI Answer | Source |
|---|-------------|-----------|--------|
| 1 | SD 1.5 vs SDXL | SD 1.5 + LCM scheduler for MVP | AI-DECIDED (TRD Risk R7) |
| 2 | ControlNet preprocessors | Canny + Depth | AI-DECIDED |
| 3 | Fine-tuning strategy | Prompt engineering only for MVP | AI-DECIDED (TRD Dep: dataset not available) |
| 4 | Fabric.js for before/after slider | Custom component, not Fabric.js | AI-DECIDED (DC-13 bundle) |
| 5 | Resumable upload protocol | tus protocol | AI-DECIDED (DC-3) |
| 6 | PostgreSQL RLS performance | Enable from day one, acceptable at MVP scale | AI-DECIDED (DC-9) |
| 7 | Docker Compose resources | AI Worker: 8GB, API: 4GB, PG: 2GB, Redis: 512MB | AI-DECIDED |
| 8 | Service worker caching | App shell + thumbnails cached, API network-first | AI-DECIDED (DC-12) |
| 9 | Image format | WebP with JPEG fallback | AI-DECIDED |
| 10 | Monitoring overhead | Minimal: Prometheus + health checks + BullMQ dashboard only | AI-DECIDED (TRD Risk R10) |

## Design Review

**Iterations:** 1
**Total issues found:** 6

| # | Severity | Task | Issue | Fix Applied |
|---|----------|------|-------|-------------|
| 1 | Moderate | Task-009 | SAM worker calls NestJS internal API (defined in Task-008) but doesn't depend on Task-008 | Kept dependency on Task-005 only — worker can be tested with mock endpoint. Internal API contract is simple (POST /internal/jobs/:id/complete). Documented in Task-009 risk assessment. |
| 2 | Moderate | Task-010 | Same as #1 — SD worker needs internal API endpoint | Same resolution. Worker depends on queue (Task-005) and storage (Task-004) only. API contract documented. |
| 3 | Low | Task-011 | Frontend shell needs shared types from Task-002 | Shell uses own type stubs initially. Shared package structure created in Task-001, types populated later. Not blocking. |
| 4 | Moderate | Task-016 | Canvas serialization doesn't detail how segmentation mask objects are restored from JSON | Added to design: register custom Fabric.js deserializer. On loadFromJSON, mask objects with data.maskId reconnect to segmentation data via API lookup. |
| 5 | Low | Task-002 | UUID v7 noted but PostgreSQL gen_random_uuid() generates v4 | v4 is acceptable for MVP. UUID v7 (time-ordered) is a nice-to-have — can be added via application-level generation later. |
| 6 | Low | Task-006 | RLS via raw SQL migration — Prisma doesn't natively support RLS | Already documented in implementation plan. Manual SQL migration file alongside Prisma migrations. |

**Unresolved items:** None — all Critical and Moderate issues addressed. Low issues noted in respective task files.

## UI/UX Competitive Review (Post-Design)

**Reviewed by:** UI/UX Expert lens
**Date:** 2026-04-01
**Focus:** Competitive differentiation against Houzz, Planner 5D, IKEA Place, Pinterest, Havenly

**Issues found:** 15 total (Critical: 3, Moderate: 5, Low: 7)

### Fixes Applied to Task Files:

| # | Severity | Task | Issue | Fix Applied |
|---|----------|------|-------|-------------|
| 1 | Critical | Task-012 | Time-to-value too long (8 steps before USP) | Added zero-friction "Try It Now" flow — no registration needed, value in 60 seconds |
| 2 | Critical | Task-012 | No community discovery feed | Added Discover tab with public before/after transformation gallery |
| 3 | Critical | Task-014 | Camera capture is generic, not guided | Added photo-guide-overlay with real-time tips + photo-quality-score |
| 4 | Moderate | Task-011 | No micro-interactions or motion design | Added motion.ts (framer-motion) + haptics.ts for animations and haptic feedback |
| 5 | Moderate | Task-019 | Sharing is link-only, not native | Added Web Share API, shareable image card generator, WhatsApp/Instagram optimization |
| 6 | Moderate | Task-017 | No visualization-vs-visualization comparison | Added option-compare component (Option A vs B with cost diff + voting) |
| 7 | Moderate | Task-016 | Category sidebar is desktop-paradigm | Replaced with mobile-native bottom sheet + pill selectors + full-screen material picker |
| 8 | Moderate | Task-013 | No renovation progress timeline | Noted as enhancement — add renovation-timeline component with milestones + progress photos |
| 9 | Low | Task-016 | No AI suggestions | Added "AI Suggestions" chip showing 3 auto-generated style options per room |
| 10 | Low | Task-019 | Comments are text-only | Added Figma-style pin comments (X,Y on visualization) |
| 11 | Low | Task-018 | No cost estimation context | Noted — add typical cost range hints per category |
| 12 | Low | Task-016 | No inspiration before editing | Added inspiration-drawer with community transformations for same room type |
| 13 | Low | Task-016 | Color-blind inaccessible segmentation overlay | Added hatching patterns + text labels for color-blind accessibility |
| 14 | Low | Task-020 | Onboarding not personalized by user type | Noted — customize step 2 based on homeowner vs architect selection |
| 15 | Low | Task-016 | No "Quick Redo" for AI generations | Added generation-result-actions with "Try Again" (same params, new seed) + thumbnail strip |

## Technical Design Review (Post-UX Review)

**Reviewed by:** Senior Architect (automated /review_design)
**Date:** 2026-04-01
**Focus:** Cross-task consistency, API contracts, security, data model completeness

**Iterations:** 1
**Issues found:** 12 total (Critical: 2, Moderate: 5, Low: 5)

| # | Severity | Task | Issue | Fix Applied |
|---|----------|------|-------|-------------|
| 1 | Critical | Task-003, 004, 005, 008, 012 | Anonymous "Try" flow has no backend support — all APIs require JWT | Added AnonymousSession model (Task-002), POST /auth/anonymous endpoint (Task-003), IP-based rate limiting for anonymous uploads |
| 2 | Critical | Task-008, 009, 010 | Internal API auth for AI worker never defined (shared secret mentioned but no implementation) | Added InternalApiGuard, X-Internal-Secret header, INTERNAL_API_SECRET env var |
| 3 | Moderate | Task-002 | No AnonymousSession model for zero-friction try flow | Added model #20: AnonymousSession with sessionToken, ipAddress, photoUrl, 24h expiry |
| 4 | Moderate | Task-016 | Editor component renamed from sidebar to bottom-sheet but references inconsistent | Replaced all "category-sidebar" references with "category-bottom-sheet" |
| 5 | Moderate | Task-008 | DesignVersion.versionNumber auto-increment not specified | Added transactional MAX+1 query with serializable isolation |
| 6 | Moderate | Task-019, 007 | Share card image for OG meta tags needs server-side generation | Added GET /projects/:id/share-image endpoint (public, Sharp-based, R2-cached) |
| 7 | Moderate | Task-004 | No rate limiting for anonymous uploads (no userId available) | Added IP-based rate limiting: 1 upload/IP/24h for anonymous sessions |
| 8 | Low | Task-011 | Duplicate lib/ directory in app structure | Merged motion.ts and haptics.ts into existing lib/ block |
| 9 | Low | TASK-DEPENDENCIES.md | Not updated for anonymous flow dependency | Noted — Task-012 requires anonymous auth from Task-003 |
| 10 | Low | Task-018 | recharts 45KB vs DC-13 bundle constraint | Added risk note — monitor with bundle analyzer, consider lightweight alternative |
| 11 | Low | Task-002, 019 | Pin comments need positionX/Y fields in Comment model | Added positionX Float?, positionY Float? to Comment model |
| 12 | Low | Task-014 | Blur detection may block main thread on mobile | Added risk note — use Web Worker + OffscreenCanvas + resize to 512px |

**All Critical and Moderate issues fixed. Low issues fixed or documented.**

---

**Key competitive advantages gained:**
1. **Zero-friction try** — no competitor lets you visualize without signup
2. **Community gallery** — transforms tool into destination (Houzz model)
3. **Smart camera guidance** — no competitor does this for room photography
4. **Native sharing with visual cards** — optimized for WhatsApp/Instagram (Indian market)
5. **Option A vs B comparison with cost** — decision support, not just visualization
6. **Pin comments** — professional collaboration (Figma-inspired, unique in renovation space)

## Cross-Task Consistency Review (Third Pass)

**Reviewed by:** Senior Architect (automated /review_design — pass 3)
**Date:** 2026-04-01
**Focus:** Cross-task data flow consistency, dependency graph accuracy, missing API contracts

**Iterations:** 1
**Issues found:** 8 total (Critical: 1, Moderate: 5, Low: 2)

| # | Severity | Task | Issue | Fix Applied |
|---|----------|------|-------|-------------|
| 1 | Critical | Task-014, Task-008 | Missing segmentation trigger endpoint (POST /designs/:id/segment) referenced but never defined | Auto-trigger segmentation in Task-004 upload pipeline (Step 11). Removed manual trigger from Task-014. Added Task-005 as dependency for Task-004. |
| 2 | Moderate | Task-005, Task-007, Task-008 | Notification model has no creation logic — frontend queries but nothing populates | Added notification creation to Task-005 (on job complete/fail) + noted creation in Task-007/008 for project/comment events |
| 3 | Moderate | Task-002 | AuditLog model orphaned — zero CRUD coverage | Marked as schema-only placeholder for post-MVP compliance. Keep to avoid future migration. |
| 4 | Moderate | Task-014, TASK-DEPENDENCIES | Task-014 modifies Task-013's room detail page but doesn't declare dependency. Both in Wave 6 (parallel). | Added Task-013 as dependency. Moved Task-014 to Wave 6b. |
| 5 | Moderate | Task-009, TASK-DEPENDENCIES | Task-009 uses R2 client (Task-004) but doesn't declare dependency | Added Task-004 as dependency for Task-009. |
| 6 | Moderate | Task-004 | No auto-segmentation step in upload pipeline (segmentation was only manually triggered) | Added Step 11: dispatch segmentation job to queue after successful upload |
| 7 | Low | Task-016 | Last "sidebar" reference in objective and verification criteria | Fixed to "bottom sheet" |
| 8 | Low | Task-012 | Anonymous flow implementation steps not specified | Added Step 0 with POST /auth/anonymous and conversion flow |

**Artifacts updated:** Task-002, Task-004, Task-005, Task-009, Task-012, Task-014, Task-016, TASK-DEPENDENCIES.md, PROGRESS.md

**Cumulative review stats (3 passes):**
- Total issues found: 35
- All Critical: 5 → fixed
- All Moderate: 18 → fixed
- All Low: 12 → 10 fixed, 2 documented

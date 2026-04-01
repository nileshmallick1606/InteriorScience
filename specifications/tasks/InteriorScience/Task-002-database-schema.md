# Task-002 — Database Schema & Prisma Models

## Status: Not Started
## Depends On: None
## Blocked By: None

### 1. Objective
- **What:** Define the complete Prisma schema for all InteriorScience data entities, generate initial migration, create seed script skeleton, and export shared types.
- **Before:** Empty prisma/ directory.
- **After:** Complete Prisma schema with all models, relations, indexes, enums. Migration applied to dev PostgreSQL. Prisma Client generated with types exported to @interiorscience/shared.

### 2. Design Constraints
- **DC-7:** User data deletion must cascade completely: account -> projects -> rooms -> photos -> visualizations -> canvas states -> comments. Implement via Prisma `onDelete: Cascade`.
- **DC-9:** All user-data tables must support tenant scoping by user_id or organization_id. Include these columns on all relevant tables.
- **DC-10:** Every visualization must store the model version that generated it. Visualizations are immutable.
- **DC-11:** Canvas state stored as JSON in database for every design.
- UUIDs (v7) as primary keys on all tables. snake_case in DB, camelCase in app via Prisma mapping.
- JSONB columns for flexible metadata (room dimensions, design parameters).
- Soft deletes (deleted_at) on User, Project, Room, Design tables for GDPR data purge workflow.

### 3. Detailed Design

**Enums:**
```
UserRole: FREE_USER, PRO_USER, ARCHITECT_INDIVIDUAL, ARCHITECT_ORG_ADMIN, ARCHITECT_ORG_MEMBER, PLATFORM_ADMIN
ProjectRole: OWNER, EDITOR, VIEWER
RoomType: BATHROOM, KITCHEN, BEDROOM, LIVING_ROOM, DINING_ROOM, BALCONY, UTILITY, CUSTOM
RenovationCategory: CIVIL, FURNISHINGS, BATHROOM, KITCHEN, ELECTRICAL, OTHER
DesignStatus: DRAFT, IN_PROGRESS, COMPLETED, ARCHIVED
ProjectStatus: PLANNING, IN_PROGRESS, COMPLETED, ARCHIVED
JobStatus: QUEUED, PROCESSING, COMPLETED, FAILED
JobType: SEGMENTATION, VISUALIZATION
```

**Models (19 total):**

1. **User** — id, email, passwordHash?, name, avatarUrl?, role (UserRole), googleId?, emailVerified, preferences (Json), createdAt, updatedAt, deletedAt?
2. **Organization** — id, name, logoUrl?, settings (Json), createdAt, updatedAt
3. **OrgMember** — id, userId, orgId, role (ADMIN/MEMBER), joinedAt
4. **Project** — id, name, description?, status (ProjectStatus), overallBudget?, currency, timeline?, createdBy, orgId?, lockedBy?, lockedAt?, createdAt, updatedAt, deletedAt?
5. **ProjectMember** — id, projectId, userId, role (ProjectRole), invitedAt, acceptedAt?
6. **Room** — id, projectId, name, type (RoomType), customType?, dimensions (Json), budget?, notes?, sortOrder, createdAt, updatedAt, deletedAt?
7. **RoomPhoto** — id, roomId, originalUrl, thumbnailUrl?, width?, height?, sizeBytes?, mimeType, uploadedBy, createdAt
8. **Segmentation** — id, roomPhotoId, masks (Json), labels (Json), modelVersion, processingTimeMs?, jobId?, createdAt
9. **Design** — id, roomId, name, category (RenovationCategory), subCategory?, status (DesignStatus), canvasState (Json), parameters (Json), createdBy, createdAt, updatedAt, deletedAt?
10. **Visualization** — id, designId, imageUrl, thumbnailUrl?, modelVersion, prompt?, parameters (Json), processingTimeMs?, width?, height?, jobId?, createdAt
11. **DesignVersion** — id, designId, versionNumber, canvasState (Json), createdAt, createdBy
12. **RoomBudget** — id, roomId, category (RenovationCategory), estimatedAmount?, actualAmount?, currency, notes?, updatedAt
13. **Comment** — id, projectId, roomId?, designId?, visualizationId?, userId, content, positionX (Float)?, positionY (Float)?, createdAt, updatedAt. positionX/Y nullable: null = regular comment, non-null = pinned comment at (X,Y) coordinates on visualization image.
14. **Template** — id, name, description?, roomType (RoomType), category (RenovationCategory), thumbnailUrl?, canvasState (Json), isSystemTemplate, tags (String[]), createdBy?, createdAt, updatedAt
15. **Notification** — id, userId, type, title, body?, data (Json), read, createdAt
16. **AIJob** — id, type (JobType), status (JobStatus), priority, inputData (Json), outputData (Json)?, errorMessage?, modelVersion?, processingTimeMs?, createdBy, roomPhotoId?, designId?, createdAt, startedAt?, completedAt?
17. **ShareLink** — id, projectId, token (unique), role (ProjectRole), expiresAt?, createdBy, createdAt
18. **AuditLog** — id, userId, action, entityType, entityId, metadata (Json), ipAddress?, createdAt. **Note: Schema-only for MVP — no CRUD operations implemented. Placeholder for post-MVP compliance/audit requirements (from E9 multi-tenancy decision). Keep in schema to avoid future migration.**
19. **RefreshToken** — id, userId, token (unique), expiresAt, createdAt
20. **AnonymousSession** — id, sessionToken (unique), ipAddress, photoUrl?, visualizationUrl?, canvasState (Json)?, createdAt, expiresAt (default: now + 24h). Supports zero-friction "Try" flow for unauthenticated users. Expired sessions cleaned up daily via scheduled job.

**Key Relations:**
- User 1—N OrgMember N—1 Organization
- User 1—N ProjectMember N—1 Project
- Project 1—N Room 1—N RoomPhoto
- Room 1—N Design 1—N Visualization
- Room 1—N RoomBudget
- Design 1—N DesignVersion
- RoomPhoto 1—N Segmentation
- Project 1—N Comment
- User 1—N Notification
- All cascading deletes from User and Project

**Indexes:**
- Composite: (project_id, room_id), (user_id, role), (project_id, status)
- Unique: User.email, User.googleId, ShareLink.token, RefreshToken.token, AnonymousSession.sessionToken
- GIN: Design.parameters, Room.dimensions (JSONB)
- Partial: WHERE deleted_at IS NULL on soft-delete tables

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | prisma/schema.prisma | Complete database schema | High |
| CREATE | prisma/seed.ts | Seed script skeleton | Low |
| MODIFY | apps/api/package.json | Add prisma, @prisma/client dependencies | Low |
| MODIFY | packages/shared/src/types/index.ts | Export Prisma-generated types | Low |
| MODIFY | packages/shared/src/constants/index.ts | Export enum values, room types, categories | Low |

### 5. Dependency & Reference Check
- [ ] Prisma CLI installed as devDependency in apps/api
- [ ] @prisma/client installed as dependency in apps/api
- [ ] DATABASE_URL in .env points to Docker Compose PostgreSQL
- [ ] prisma generate runs successfully
- [ ] prisma migrate dev creates migration
- [ ] Prisma-generated types accessible from @interiorscience/shared

### 6. Implementation Plan

**Step 1:** Add Prisma dependencies to apps/api
- File: `apps/api/package.json`
- Action: MODIFY
- Details: Add prisma (devDep) and @prisma/client (dep). Add scripts: "prisma:generate", "prisma:migrate", "prisma:seed".

**Step 2:** Create Prisma schema
- File: `prisma/schema.prisma`
- Action: CREATE
- Details: Define all 20 models with enums, relations, indexes, and @@map directives for snake_case DB column names. Use @default(uuid()) for IDs. Define cascade deletes. Add JSONB columns with Json type.

**Step 3:** Generate migration and client
- Run: `npx prisma migrate dev --name init`
- Run: `npx prisma generate`
- Verify: Migration SQL created, Prisma Client generated

**Step 4:** Create seed script skeleton
- File: `prisma/seed.ts`
- Action: CREATE
- Details: Create script that seeds: 1 admin user, 1 demo homeowner, 1 demo architect, 1 sample project with 2 rooms, 5 system templates. Actual template content added in Task-020.

**Step 5:** Export shared types
- File: `packages/shared/src/types/index.ts`
- Action: MODIFY
- Details: Re-export Prisma-generated enums (UserRole, ProjectRole, RoomType, etc.) and selected model types. Export type aliases for common DTOs (CreateProjectInput, etc.).

**Step 6:** Export shared constants
- File: `packages/shared/src/constants/index.ts`
- Action: MODIFY
- Details: Export ROOM_TYPES array with labels, RENOVATION_CATEGORIES with sub-categories, DEFAULT_BUDGET_CURRENCY, MAX_UPLOAD_SIZE, etc.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Schema design errors requiring migration rework | High | Review schema against TRD data entity diagram before implementing. Use prisma migrate dev (not deploy) during development. |
| JSONB columns without validation allow corrupt data | Med | Define TypeScript interfaces for all Json fields. Validate at API layer (class-validator in NestJS) before storage. |
| Cascade delete chain too deep (perf on large accounts) | Low | At MVP scale (<10K users), cascade depth is acceptable. Add batch deletion for large accounts post-MVP. |
| UUID v7 not natively supported by Prisma | Med | Use @default(dbgenerated("gen_random_uuid()")) or application-level UUID generation via uuid package with v7 support. |

### 8. Testing Strategy
- **Verify:** `prisma migrate dev` applies cleanly to empty database
- **Verify:** `prisma generate` creates client without errors
- **Verify:** All 20 models accessible via PrismaClient
- **Verify:** Cascade deletes work: delete User → all related data deleted
- **Verify:** Unique constraints enforced (duplicate email, duplicate token)
- **Verify:** JSONB columns accept and return structured data
- **Verify:** Indexes created (check via `\d+ table_name` in psql)
- **Verify:** Shared types importable from @interiorscience/shared
- **Verify:** Seed script runs without errors

### 9. Verification Criteria
- [ ] prisma migrate dev succeeds — migration created
- [ ] prisma generate succeeds — client generated
- [ ] All 8 enums defined and accessible
- [ ] All 20 models created with correct relations
- [ ] Cascade deletes verified (User deletion cascades through all child records)
- [ ] Unique constraints on email, googleId, token fields
- [ ] GIN indexes on JSONB columns
- [ ] Partial indexes on deleted_at columns
- [ ] Seed script runs and creates sample data
- [ ] Shared types exported and importable

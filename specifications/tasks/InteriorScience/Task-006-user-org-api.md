# Task-006 — User & Organization API

## Status: Not Started
## Depends On: Task-003
## Blocked By: Task-003

### 1. Objective
- **What:** Implement User profile CRUD, Organization CRUD, member management, and PostgreSQL Row-Level Security policies.
- **Before:** Auth module creates users during registration but no profile management or organization features.
- **After:** Users can update profiles, create/join organizations, manage org members (invite, remove, change roles). RLS policies enforce data isolation at the database level.

### 2. Design Constraints
- **DC-9:** All database queries for user data must be scoped by user_id or organization_id. Enforce via PostgreSQL RLS policies AND application-level middleware.
- **DC-7:** User data deletion must cascade completely. Implement soft-delete (set deleted_at) with scheduled hard-delete.
- **DC-14:** All endpoints validate input via class-validator DTOs.
- Self-declaration for architect role (no verification in MVP).

### 3. Detailed Design

**NestJS Modules:**
- `apps/api/src/modules/user/` — User profile management
- `apps/api/src/modules/organization/` — Organization and member management

**User Module Files:**
- `user.controller.ts` — GET /users/me, PATCH /users/me, DELETE /users/me
- `user.service.ts` — Profile CRUD, account deletion (soft-delete), preferences update
- `dto/update-profile.dto.ts` — name, avatarUrl, preferences validation

**Organization Module Files:**
- `organization.controller.ts` — POST /organizations, GET /organizations/:id, PATCH /organizations/:id, DELETE /organizations/:id, POST /organizations/:id/members, DELETE /organizations/:id/members/:userId, PATCH /organizations/:id/members/:userId/role
- `organization.service.ts` — Org CRUD, member invite/remove/role-change, org settings
- `dto/create-org.dto.ts`, `dto/update-org.dto.ts`, `dto/invite-member.dto.ts`
- `guards/org-member.guard.ts` — Verifies user is member of the org
- `guards/org-admin.guard.ts` — Verifies user is admin of the org

**RLS Policies (raw SQL migration):**
- Enable RLS on: Project, Room, RoomPhoto, Design, Visualization, Comment, RoomBudget
- Policy: Users can only see/modify rows where they are a ProjectMember or the row's org matches their org
- Prisma middleware sets `current_setting('app.current_user_id')` on each request

**Prisma Middleware:**
- `apps/api/src/common/prisma/tenant-context.middleware.ts` — Sets PostgreSQL session variable `app.current_user_id` before each query, enabling RLS policies

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/user/user.module.ts | User module | Low |
| CREATE | apps/api/src/modules/user/user.controller.ts | Profile endpoints | Low |
| CREATE | apps/api/src/modules/user/user.service.ts | Profile business logic | Low |
| CREATE | apps/api/src/modules/user/dto/*.ts | Profile DTOs | Low |
| CREATE | apps/api/src/modules/organization/organization.module.ts | Org module | Low |
| CREATE | apps/api/src/modules/organization/organization.controller.ts | Org endpoints | Med |
| CREATE | apps/api/src/modules/organization/organization.service.ts | Org business logic | Med |
| CREATE | apps/api/src/modules/organization/dto/*.ts | Org DTOs | Low |
| CREATE | apps/api/src/modules/organization/guards/*.ts | Org guards | Med |
| CREATE | apps/api/src/common/prisma/tenant-context.middleware.ts | RLS context setter | High |
| CREATE | prisma/migrations/XXXX_add_rls_policies/migration.sql | RLS SQL policies | High |
| MODIFY | apps/api/src/app.module.ts | Import UserModule, OrganizationModule | Low |

### 5. Dependency & Reference Check
- [ ] Auth guards (JwtAuthGuard, @Roles) available from Task-003
- [ ] User, Organization, OrgMember Prisma models from Task-002
- [ ] PrismaService available for database operations

### 6. Implementation Plan

**Step 1:** Create User module with profile CRUD endpoints. Implement soft-delete for account deletion (set deleted_at, don't actually delete).

**Step 2:** Create Organization module with full CRUD + member management. Only ARCHITECT_ORG_ADMIN can create orgs. Only org admins can invite/remove/change member roles.

**Step 3:** Create org guards (OrgMemberGuard, OrgAdminGuard) that check OrgMember table.

**Step 4:** Create Prisma middleware for tenant context. On each request, set PostgreSQL session variable `SET LOCAL app.current_user_id = 'xxx'`.

**Step 5:** Create RLS migration. Write raw SQL to enable RLS and create policies on relevant tables. Policy: `USING (EXISTS (SELECT 1 FROM project_member WHERE project_member.project_id = [table].project_id AND project_member.user_id = current_setting('app.current_user_id')::uuid))`.

**Step 6:** Register modules in AppModule.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| RLS policies break Prisma queries | High | Test RLS thoroughly with different user contexts. Use Prisma $executeRaw for setting session variables. Keep RLS policies simple. |
| RLS performance impact | Med | Benchmark with 1K users / 10K projects. Add indexes on foreign keys used in RLS policies. |
| Soft-delete orphans related data | Med | Scheduled job to hard-delete soft-deleted users after 30 days (cascading via Prisma). |

### 8. Testing Strategy
- **Unit:** User service updates profile correctly
- **Unit:** Org service creates org and adds creator as admin
- **Integration:** User A cannot see User B's projects (RLS)
- **Integration:** Org admin can invite/remove members
- **Integration:** Non-admin cannot manage org members
- **Edge:** Delete user → soft-delete sets deleted_at, login blocked
- **Edge:** RLS prevents cross-tenant data access at DB level

### 9. Verification Criteria
- [ ] GET /users/me returns current user profile
- [ ] PATCH /users/me updates profile fields
- [ ] DELETE /users/me soft-deletes account
- [ ] POST /organizations creates org with creator as admin
- [ ] Member management (invite, remove, role change) works
- [ ] Org guards enforce admin-only operations
- [ ] RLS policies active — cross-tenant queries return empty results
- [ ] Tenant context middleware sets session variable on every request

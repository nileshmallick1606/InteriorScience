# Task-013 — Project & Room Management UI

## Status: Not Started
## Depends On: Task-007, Task-012
## Blocked By: Task-007, Task-012

### 1. Objective
- **What:** Implement the frontend pages for project listing, project creation/editing, project detail, room management, and room detail with photo gallery.
- **Before:** Dashboard page exists but no project management UI.
- **After:** Users can create projects, add rooms with type selection, view project detail with room list, manage project members, and see room photo galleries. Budget overview visible at project level.

### 2. Design Constraints
- **DC-8:** Show project lock indicator when another user is editing. "This project is being edited by [user]" message.
- **DC-13:** Lazy load images, skeleton loaders, pagination.
- **PRD:** Room types: bathroom, kitchen, bedroom, living room, dining room, balcony, utility, custom.
- **PRD:** Navigation: project list → project detail → room detail (breadcrumb).

### 3. Detailed Design

**Pages:**
- `(main)/projects/page.tsx` — Project list (grid/list view toggle, status filter, search)
- `(main)/projects/new/page.tsx` — Create project form (name, description, budget, timeline)
- `(main)/projects/[id]/page.tsx` — Project detail (rooms grid, members, budget summary, share button)
- `(main)/projects/[id]/rooms/[roomId]/page.tsx` — Room detail (photos, designs, budget by category)
- `(main)/projects/[id]/settings/page.tsx` — Project settings (edit meta, manage members, delete)

**Components:**
- `components/project/project-list.tsx` — Grid of project cards with status badges
- `components/project/create-project-form.tsx` — Form with validation
- `components/project/project-header.tsx` — Title, status, lock indicator, share/settings buttons
- `components/project/member-list.tsx` — Project members with role badges
- `components/project/invite-member-dialog.tsx` — Email + role selection dialog
- `components/room/room-grid.tsx` — Room cards within project (thumbnail, type badge, design count)
- `components/room/add-room-dialog.tsx` — Room type selector with icons
- `components/room/room-header.tsx` — Room name, type, edit button
- `components/room/photo-gallery.tsx` — Grid of room photos with lightbox

**TanStack Query Hooks:**
- `useProjects()` — GET /projects with pagination
- `useProject(id)` — GET /projects/:id
- `useCreateProject()` — POST /projects mutation
- `useRooms(projectId)` — GET /projects/:id/rooms
- `useProjectMembers(projectId)` — Member CRUD mutations

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(main)/projects/page.tsx | Project list page | Med |
| CREATE | apps/web/src/app/(main)/projects/new/page.tsx | Create project page | Low |
| CREATE | apps/web/src/app/(main)/projects/[id]/page.tsx | Project detail page | Med |
| CREATE | apps/web/src/app/(main)/projects/[id]/rooms/[roomId]/page.tsx | Room detail page | Med |
| CREATE | apps/web/src/app/(main)/projects/[id]/settings/page.tsx | Project settings | Low |
| CREATE | apps/web/src/components/project/*.tsx | 5 project components | Med |
| CREATE | apps/web/src/components/room/*.tsx | 4 room components | Med |
| CREATE | apps/web/src/hooks/use-projects.ts | Project query hooks | Low |
| CREATE | apps/web/src/hooks/use-rooms.ts | Room query hooks | Low |
| MODIFY | apps/web/src/messages/en.json | Add project/room strings | Low |

### 5. Dependency & Reference Check
- [ ] Project & Room API endpoints available (Task-007)
- [ ] UI components from Task-011
- [ ] Auth store and API client from Task-011
- [ ] Dashboard page from Task-012

### 6. Implementation Plan

**Step 1:** Create TanStack Query hooks for project and room CRUD.

**Step 2:** Create project list page with grid view, status filter, and "New Project" FAB.

**Step 3:** Create project form with name, description, budget (currency + amount), timeline fields.

**Step 4:** Create project detail page: header (title, lock indicator, share), room grid, members sidebar, budget summary card.

**Step 5:** Create room components: add-room dialog (room type selector with icons), room grid cards, photo gallery with lightbox.

**Step 6:** Create room detail page: header, photo gallery, designs section (placeholder — populated in Task-016), budget by category.

**Step 7:** Create project settings page: edit metadata, member management (invite/remove/role change), delete project with confirmation.

**Step 8:** Add breadcrumb navigation: Dashboard > Projects > [Project Name] > [Room Name].

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Project list slow with many projects | Low | Pagination (20 per page). Thumbnail lazy loading. Virtual scrolling if needed post-MVP. |
| Lock indicator stale (WebSocket disconnect) | Med | Poll lock status every 30s as fallback. Show "connection lost" banner. |

### 8. Testing Strategy
- **Integration:** Create project → see in list → open detail → add room → see room in grid
- **Visual:** Project cards show correct status badges and thumbnails
- **Visual:** Room type icons render correctly
- **Edge:** Free user with 3 projects → "New Project" shows upgrade prompt
- **Edge:** Locked project → shows lock indicator, editing disabled

### 9. Verification Criteria
- [ ] Project list displays with pagination and filtering
- [ ] Create project form validates and creates via API
- [ ] Project detail shows rooms, members, budget summary
- [ ] Room detail shows photo gallery
- [ ] Add room dialog with room type selection
- [ ] Project member management (invite, remove, role change)
- [ ] Lock indicator shows when another user is editing
- [ ] Breadcrumb navigation works across all levels
- [ ] Skeleton loaders during data fetch

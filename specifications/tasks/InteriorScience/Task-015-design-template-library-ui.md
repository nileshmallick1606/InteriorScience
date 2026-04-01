# Task-015 — Design Template Library UI

## Status: Not Started
## Depends On: Task-008, Task-012
## Blocked By: Task-008, Task-012

### 1. Objective
- **What:** Implement the design template library browsing experience: grid of templates filterable by room type and category, template detail view, and "apply to design" flow.
- **Before:** Template API exists (Task-008) but no frontend to browse templates.
- **After:** Users can browse the "Library" tab, filter templates by room type (bathroom, kitchen, etc.) and category (civil, furnishings, etc.), view template details (preview image, description), and apply a template to an existing design.

### 2. Design Constraints
- **DC-13:** Lazy load template thumbnails. Virtual scroll for large template grids.
- **PRD F9:** Templates organized by room type and category. E.g., "Modern Minimalist Bathroom," "Rustic Kitchen."
- **PRD IA:** Design Library accessible via bottom nav "Library" tab.

### 3. Detailed Design

**Pages:**
- `(main)/library/page.tsx` — Template library grid with filters

**Components:**
- `components/library/template-grid.tsx` — Responsive grid of template cards
- `components/library/template-card.tsx` — Card: thumbnail, name, room type badge, category badge
- `components/library/template-filters.tsx` — Chip-based filters: room type tabs + category dropdown
- `components/library/template-detail-dialog.tsx` — Full preview, description, tags, "Apply to Design" CTA
- `components/library/apply-template-flow.tsx` — Select project → select room → select/create design → apply

**TanStack Query Hooks:**
- `useTemplates(filters)` — GET /templates with roomType, category, tags filters
- `useTemplate(id)` — GET /templates/:id
- `useApplyTemplate()` — POST /designs/:id/apply-template/:templateId mutation

**Filter UX:**
- Top: room type horizontal scroll tabs (All, Bathroom, Kitchen, Bedroom, Living Room, ...)
- Below: category chip filter (All, Civil, Furnishings, Bathroom Fittings, Kitchen, Electrical)
- Search bar for text search within templates
- Results update in real-time as filters change

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(main)/library/page.tsx | Library page | Med |
| CREATE | apps/web/src/components/library/template-grid.tsx | Template grid | Low |
| CREATE | apps/web/src/components/library/template-card.tsx | Template card | Low |
| CREATE | apps/web/src/components/library/template-filters.tsx | Filter UI | Low |
| CREATE | apps/web/src/components/library/template-detail-dialog.tsx | Detail dialog | Low |
| CREATE | apps/web/src/components/library/apply-template-flow.tsx | Apply flow | Med |
| CREATE | apps/web/src/hooks/use-templates.ts | Template query hooks | Low |
| MODIFY | apps/web/src/messages/en.json | Add library strings | Low |

### 5. Dependency & Reference Check
- [ ] Template API endpoints from Task-008
- [ ] UI components from Task-011
- [ ] Project/Room query hooks from Task-013

### 6. Implementation Plan

**Step 1:** Create template query hooks with filter parameters.

**Step 2:** Create template card component with thumbnail, name, badges.

**Step 3:** Create filter component with room type tabs and category chips.

**Step 4:** Create template grid with responsive columns (2 on mobile, 3 on tablet, 4 on desktop).

**Step 5:** Create template detail dialog with preview and "Apply" button.

**Step 6:** Create apply-template flow: project selector → room selector → design selector (or create new) → apply → redirect to editor.

**Step 7:** Assemble library page.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Empty template library (no seed content yet) | Med | Show "Templates coming soon" message if empty. Seed content added in Task-020. |
| Template thumbnails slow to load | Low | Lazy loading with blur-up placeholder. WebP format. CDN-cached. |

### 8. Testing Strategy
- **Integration:** Browse library → filter by bathroom → see bathroom templates
- **Integration:** Open template detail → apply to existing design → canvas state updated
- **Visual:** Grid renders correctly on mobile (2 columns) and desktop (4)
- **Edge:** No templates match filter → show "No templates found" empty state
- **Edge:** Apply template to design with existing canvas → confirm overwrite dialog

### 9. Verification Criteria
- [ ] Library page renders template grid
- [ ] Room type filter tabs work
- [ ] Category filter chips work
- [ ] Template detail dialog shows preview and metadata
- [ ] Apply template flow works end-to-end
- [ ] Lazy loading of thumbnails
- [ ] Empty state when no templates match
- [ ] Responsive grid (2/3/4 columns by breakpoint)

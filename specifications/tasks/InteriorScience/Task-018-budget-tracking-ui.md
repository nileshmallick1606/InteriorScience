# Task-018 — Budget Tracking UI

## Status: Not Started
## Depends On: Task-007, Task-013
## Blocked By: Task-007, Task-013

### 1. Objective
- **What:** Implement budget tracking interface: per-project summary, per-room breakdown, per-category (civil, furnishings, bathroom, kitchen, electrical, other) estimated vs. actual amounts, and visual charts.
- **Before:** Budget API exists (Task-007) but no frontend for viewing/editing budgets.
- **After:** Users can set and track budgets at project/room/category levels, see visual pie/bar charts, compare estimated vs. actual spending, and get budget health indicators (on track, over budget, under budget).

### 2. Design Constraints
- **DC-13:** Charts rendered with lightweight library (no D3.js — too heavy). Use recharts or chart.js via react-chartjs-2.
- **PRD F10:** Budget editable at all levels. Visual summary with charts.
- Amounts stored as integers (cents/paise). Display with currency formatting.

### 3. Detailed Design

**Pages:**
- Budget section within project detail page (Task-013)
- `(main)/projects/[id]/budget/page.tsx` — Full budget dashboard for project

**Components:**
- `components/budget/budget-summary-card.tsx` — Total estimated vs actual, progress bar, health badge
- `components/budget/budget-by-room.tsx` — Table: room name | estimated | actual | variance
- `components/budget/budget-by-category.tsx` — Pie/donut chart: spending breakdown by category
- `components/budget/budget-edit-dialog.tsx` — Edit estimated/actual amounts per room/category
- `components/budget/budget-chart.tsx` — Bar chart: estimated vs actual per room or category
- `components/budget/currency-input.tsx` — Input with currency symbol, thousands separator, decimal handling

**Chart Library:** recharts (lightweight, React-native, tree-shakeable, ~45KB gzipped)

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(main)/projects/[id]/budget/page.tsx | Budget page | Med |
| CREATE | apps/web/src/components/budget/budget-summary-card.tsx | Summary card | Low |
| CREATE | apps/web/src/components/budget/budget-by-room.tsx | Room breakdown | Low |
| CREATE | apps/web/src/components/budget/budget-by-category.tsx | Category chart | Med |
| CREATE | apps/web/src/components/budget/budget-edit-dialog.tsx | Edit dialog | Low |
| CREATE | apps/web/src/components/budget/budget-chart.tsx | Bar chart | Med |
| CREATE | apps/web/src/components/budget/currency-input.tsx | Currency input | Low |
| CREATE | apps/web/src/hooks/use-budget.ts | Budget query hooks | Low |
| MODIFY | apps/web/src/app/(main)/projects/[id]/page.tsx | Add budget summary card | Low |
| MODIFY | apps/web/package.json | Add recharts | Low |
| MODIFY | apps/web/src/messages/en.json | Add budget strings | Low |

### 5. Dependency & Reference Check
- [ ] recharts installed
- [ ] Budget API endpoints from Task-007
- [ ] Project detail page from Task-013

### 6. Implementation Plan

**Step 1:** Install recharts. Create budget query hooks.

**Step 2:** Create currency input component with proper formatting.

**Step 3:** Create budget summary card (total estimated, total actual, variance, progress bar).

**Step 4:** Create budget-by-room table and budget-by-category pie chart.

**Step 5:** Create budget edit dialog for updating amounts.

**Step 6:** Create bar chart comparing estimated vs actual per room.

**Step 7:** Create full budget page. Add summary card to project detail page.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Floating point arithmetic errors in budget sums | Med | All amounts as integers (cents). Division by 100 only for display. |
| recharts bundle size impact | Low | Dynamic import for budget page. Tree-shake unused chart types. |

### 8. Testing Strategy
- **Integration:** Set budget → view summary → edit → see updated totals
- **Visual:** Pie chart shows correct category proportions
- **Edge:** Zero budget → shows "No budget set" state
- **Edge:** Over budget → red indicator and warning

### 9. Verification Criteria
- [ ] Budget summary shows estimated vs actual totals
- [ ] Per-room breakdown table displays correctly
- [ ] Per-category pie chart renders
- [ ] Budget edit dialog updates amounts via API
- [ ] Currency formatting correct
- [ ] Health indicator (on track / over / under)
- [ ] Charts render on mobile (responsive)

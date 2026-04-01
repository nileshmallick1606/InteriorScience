# Task-016 — Visualization Editor (Fabric.js Canvas)

## Status: Not Started
## Depends On: Task-008, Task-009, Task-010, Task-014
## Blocked By: Task-008, Task-009, Task-010, Task-014

### 1. Objective
- **What:** Implement the core visualization editor: Fabric.js canvas with room photo as background, segmentation mask overlay (selectable regions), category-based editing bottom sheet, editing tools (color, texture overlay, annotation), canvas state auto-save, and AI visualization trigger.
- **Before:** Room photos uploaded and segmented. Design API exists. No interactive editing surface.
- **After:** Users can open a room photo in the editor, see AI-segmented regions (walls, floor, etc.), select a region, choose a renovation category and options (e.g., Bathroom → Tiles → Marble White), trigger AI visualization, and save/resume editing sessions.

### 2. Design Constraints
- **DC-11:** Fabric.js canvas state must serialize to JSON and restore exactly. Auto-save every 30 seconds.
- **DC-1:** AI visualization triggered via BullMQ queue (never synchronous).
- **DC-10:** Each AI generation creates a new immutable Visualization record.
- **DC-13:** Fabric.js loaded dynamically (not in initial bundle). Canvas resolution limited for mobile performance.
- **PRD F8:** Editing tools: color adjustment, texture overlay, annotation/markup, text labels, undo/redo.

### 3. Detailed Design

**Page:**
- `(main)/projects/[id]/rooms/[roomId]/editor/page.tsx` — Full-screen editor

**Components:**
- `components/editor/editor-canvas.tsx` — Fabric.js canvas wrapper, handles initialization, resizing, serialization
- `components/editor/segmentation-overlay.tsx` — Renders SAM masks as selectable Fabric.js objects (semi-transparent colored regions)
- `components/editor/category-bottom-sheet.tsx` — **Mobile-native bottom sheet** (NOT sidebar) for category selection. Swipe-up panel from bottom, covers 40-60% of screen, canvas dimmed behind. Contains:
  - Category pills: Civil | Furnishings | Bathroom | Kitchen | Electrical | Other
  - Sub-category horizontal scroll pills (e.g., "Marble | Ceramic | Mosaic | Wood-look")
  - Full-screen material/color picker grid when sub-category selected
  - "AI Suggestions" chip: "3 styles recommended for this room" — shows 3 quick-preview thumbnails
- `components/editor/editing-toolbar.tsx` — Bottom toolbar: color picker, texture overlay, text, draw, undo, redo, eraser
- `components/editor/ai-generate-button.tsx` — "Visualize" FAB button. Shows confirmation with selected region + category. Triggers AI job.
- `components/editor/generation-status.tsx` — Inline status with **pulsing glow animation** around the region being processed. Progress, queue position. WebSocket-driven.
- `components/editor/generation-result-actions.tsx` — After AI result appears: "Love it" (save), **"Try Again"** (re-run same params + random seed variation — zero user input, immediate re-queue), "Adjust" (reopen category sheet). Shows last 3-4 generations as swipeable thumbnail strip for quick comparison.
- `components/editor/inspiration-drawer.tsx` — "Need inspiration?" pull-tab showing community transformations for same room type. Carousel of before/after transformations.
- `components/editor/layer-panel.tsx` — List of segmented elements as toggleable layers

**Editor Architecture:**
1. Load room photo as Fabric.js canvas background image
2. Load segmentation masks from API → create Fabric.js objects (polygons with fill opacity 0.2, stroke colored by element type, **hatching patterns per element type for color-blind accessibility**, text labels togglable via "high contrast mode")
3. User taps a segment → selected (highlighted), category bottom sheet opens
4. User selects category → sub-category → options (e.g., wall color, tile pattern)
5. Apply local preview: change segment fill color/pattern as visual indicator
6. User taps "Visualize" → dispatches AI job with: original photo URL, selected mask, category, parameters
7. Canvas state auto-saved every 30s via PUT /designs/:id/canvas

**Undo/Redo:**
- Fabric.js doesn't have built-in undo. Implement via state history stack.
- On each canvas change: push canvas.toJSON() to history array (max 50 entries)
- Undo: restore previous state. Redo: restore next state.

**Canvas Serialization:**
- `canvas.toJSON(['selectable', 'name', 'data'])` — includes custom properties
- Each segmentation mask Fabric object has data property: { elementType, maskId, segmentationId }
- Save to API: PUT /designs/:id/canvas with JSON body
- Restore: `canvas.loadFromJSON(savedState, callback)`

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(main)/projects/[id]/rooms/[roomId]/editor/page.tsx | Editor page | High |
| CREATE | apps/web/src/components/editor/editor-canvas.tsx | Fabric.js wrapper | High |
| CREATE | apps/web/src/components/editor/segmentation-overlay.tsx | Mask rendering | High |
| CREATE | apps/web/src/components/editor/category-bottom-sheet.tsx | Category selector | Med |
| CREATE | apps/web/src/components/editor/editing-toolbar.tsx | Editing tools | Med |
| CREATE | apps/web/src/components/editor/ai-generate-button.tsx | Generate trigger | Med |
| CREATE | apps/web/src/components/editor/generation-status.tsx | AI status indicator | Med |
| CREATE | apps/web/src/components/editor/layer-panel.tsx | Layer management | Low |
| CREATE | apps/web/src/hooks/use-canvas-history.ts | Undo/redo hook | Med |
| CREATE | apps/web/src/hooks/use-auto-save.ts | Auto-save hook | Low |
| CREATE | apps/web/src/hooks/use-ai-generation.ts | AI job dispatch + WebSocket status | Med |
| CREATE | apps/web/src/stores/editor.store.ts | Zustand: active tool, selected element, category | Low |
| MODIFY | apps/web/package.json | Add fabric | Low |
| MODIFY | apps/web/src/messages/en.json | Add editor strings | Low |

### 5. Dependency & Reference Check
- [ ] fabric package installed (dynamic import)
- [ ] Design API endpoints from Task-008 (canvas state CRUD, visualization trigger)
- [ ] Segmentation data from Task-009 (masks and labels)
- [ ] Queue service from Task-005 (job dispatch via API)
- [ ] WebSocket from Task-005 (job status updates)
- [ ] Photo capture from Task-014 (photos available in room)

### 6. Implementation Plan

**Step 1:** Create editor Zustand store for active tool, selected element, category state.

**Step 2:** Create Fabric.js canvas wrapper component. Dynamic import to avoid initial bundle bloat. Initialize canvas with room photo as background. Handle window resize (maintain aspect ratio).

**Step 3:** Create segmentation overlay. Fetch segmentation data from API. Convert masks to Fabric.js polygon objects. Color-code by element type. Make selectable.

**Step 4:** Create category bottom sheet. On segment selection → show category options. Hierarchical: Category → Sub-Category → Options. Category options include color picker, texture/pattern selector.

**Step 5:** Create editing toolbar. Tools: select, color fill, texture overlay, text label, free draw, eraser, undo, redo.

**Step 6:** Implement undo/redo via canvas state history stack.

**Step 7:** Implement auto-save: debounced PUT /designs/:id/canvas every 30 seconds on canvas change.

**Step 8:** Create AI generate button. On click: collect selected region + category + parameters → call POST /designs/:id/visualize → show generation status via WebSocket subscription.

**Step 9:** Create generation status component. Subscribe to WebSocket job updates. Show progress, queue position. On completion: display generated image overlay on canvas.

**Step 10:** Create layer panel. List all segmented elements. Toggle visibility. Select for editing.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Fabric.js performance on mid-range Android with large canvas | High | Limit canvas to 1024px max dimension. Use requestAnimationFrame for smooth interactions. Test on target devices. Provide "lite mode" option. |
| Canvas serialization loses custom object properties | Med | Include custom properties in toJSON() include list. Test round-trip serialization. |
| Auto-save conflicts with manual save | Low | Debounce auto-save. Show "saving..." indicator. Disable manual save during auto-save. |
| Segmentation masks don't align with canvas coordinates | Med | Transform mask coordinates to canvas space using photo dimensions ratio. Test with different photo sizes/orientations. |

### 8. Testing Strategy
- **Integration:** Open room in editor → see photo with segmentation overlay → select wall → choose color → save
- **Integration:** Trigger AI visualization → see progress → see result image
- **Integration:** Close editor → reopen → canvas restored exactly (serialization round-trip)
- **Unit:** Undo/redo stack works correctly (undo removes last change, redo restores)
- **Edge:** Very large photo (20MP) → canvas scales to max dimension
- **Edge:** No segmentation data → editor opens without overlay (manual editing only)
- **Edge:** AI generation fails → error message with retry button

### 9. Verification Criteria
- [ ] Fabric.js canvas loads with room photo background
- [ ] Segmentation masks rendered as selectable overlay regions
- [ ] Category bottom sheet shows options on region selection
- [ ] Color/texture tools modify canvas
- [ ] Undo/redo works (max 50 history entries)
- [ ] Canvas auto-saves every 30 seconds
- [ ] Canvas state serialization/deserialization round-trips exactly
- [ ] AI generation triggers via "Visualize" button
- [ ] Generation progress shown via WebSocket
- [ ] Generated image displayed on completion
- [ ] Dynamic import keeps Fabric.js out of initial bundle
- [ ] 60fps canvas interaction on mid-range Android

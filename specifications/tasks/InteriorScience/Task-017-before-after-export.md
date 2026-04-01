# Task-017 — Before/After Comparison & Export

## Status: Not Started
## Depends On: Task-016
## Blocked By: Task-016

### 1. Objective
- **What:** Implement before/after comparison component (slider + side-by-side views), visualization gallery per design, and export functionality (image download, PDF project summary).
- **Before:** Visualizations generated and displayed in editor. No comparison or export capability.
- **After:** Users can compare original photo vs. AI visualization using an interactive slider, view all visualizations for a design in a gallery, download before/after images as JPEG/PNG, and export a project summary as PDF.

### 2. Design Constraints
- **DC-10:** Visualizations immutable — gallery shows all versions with model version label.
- **DC-13:** Comparison component must be lightweight (custom, not Fabric.js). Instant client-side rendering.
- **PRD F7:** Slider-based and side-by-side comparison. Swipe/drag to reveal.
- **PRD F12:** Export before/after images as JPEG/PNG. Project summary as PDF.

### 3. Detailed Design

**Components:**
- `components/comparison/before-after-slider.tsx` — Interactive slider: original on left, visualization on right. Drag handle reveals/hides. Touch + mouse support. Pinch-zoom.
- `components/comparison/side-by-side-view.tsx` — Two images stacked or horizontal. Toggle between slider and side-by-side.
- `components/comparison/option-compare.tsx` — **Design option comparison**: side-by-side of TWO visualizations (e.g., "Marble White" vs "Ceramic Grey"). Slider reveals A vs B. Labels show option names. If budget data exists, show cost difference. "Which do you prefer?" voting buttons (useful for family sharing).
- `components/comparison/visualization-gallery.tsx` — Grid of all visualizations for a design. Each card: thumbnail, model version, timestamp, select for comparison.
- `components/export/download-button.tsx` — Download current visualization as JPEG/PNG/WebP
- `components/export/export-pdf-button.tsx` — Generate project summary PDF (html2canvas + jsPDF or @react-pdf/renderer)

**Before/After Slider Implementation:**
- Two overlapping images (position: absolute)
- Clip-path on the "after" image controlled by slider position
- Touch events: touchstart/touchmove for drag handle
- Mouse events: mousedown/mousemove for desktop
- Smooth animation via requestAnimationFrame
- Pinch-zoom via touch events (track two-finger distance)
- No Fabric.js dependency — pure React + CSS

**Export Flows:**
- **Image download:** Canvas API to composite before/after with label text → toBlob → download
- **PDF export:** Collect all rooms + designs + before/after images + budget summary → render to PDF. Use @react-pdf/renderer for structured layout. Generate on client-side (no server-side PDF generation for MVP).

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/components/comparison/before-after-slider.tsx | Slider comparison | Med |
| CREATE | apps/web/src/components/comparison/side-by-side-view.tsx | Side-by-side view | Low |
| CREATE | apps/web/src/components/comparison/visualization-gallery.tsx | Visualization grid | Low |
| CREATE | apps/web/src/components/export/download-button.tsx | Image download | Low |
| CREATE | apps/web/src/components/export/export-pdf-button.tsx | PDF export | Med |
| CREATE | apps/web/src/app/(main)/projects/[id]/rooms/[roomId]/compare/page.tsx | Comparison page | Med |
| MODIFY | apps/web/src/app/(main)/projects/[id]/rooms/[roomId]/page.tsx | Add comparison link | Low |
| MODIFY | apps/web/package.json | Add @react-pdf/renderer | Low |
| MODIFY | apps/web/src/messages/en.json | Add comparison/export strings | Low |

### 5. Dependency & Reference Check
- [ ] @react-pdf/renderer installed (dynamic import for bundle size)
- [ ] Visualization data from Design API (Task-008)
- [ ] Room photos from Storage service (Task-004)
- [ ] Editor page from Task-016 (link to comparison from editor)

### 6. Implementation Plan

**Step 1:** Create before/after slider component. Pure React + CSS clip-path approach. Handle touch and mouse events. Add pinch-zoom.

**Step 2:** Create side-by-side view component. Toggle between slider and side-by-side via tab.

**Step 3:** Create visualization gallery. Grid of visualization cards with thumbnail, timestamp, model version. Click to select for comparison.

**Step 4:** Create comparison page that combines: visualization selector + slider/side-by-side + download button.

**Step 5:** Create download button. Use Canvas API to render before/after images, add labels, export as blob for download.

**Step 6:** Create PDF export (dynamic import). Collect project data, room photos, visualizations, budget. Render to PDF with @react-pdf/renderer.

**Step 7:** Link comparison from editor and room detail pages.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Slider laggy on mobile with high-res images | Med | Use CSS clip-path (GPU-accelerated) not JS pixel manipulation. Limit comparison image to 1024px. |
| PDF generation slow for large projects | Med | Show progress indicator. Generate per-room to limit memory. Dynamic import to avoid bundle impact. |
| Pinch-zoom conflicts with browser zoom | Low | Use CSS touch-action: none on comparison container. Handle multi-touch explicitly. |

### 8. Testing Strategy
- **Visual:** Slider reveals before/after smoothly on mobile
- **Visual:** Side-by-side view shows both images at equal size
- **Integration:** Select visualization from gallery → compare with original
- **Integration:** Download before/after image → valid JPEG file
- **Integration:** Export PDF → opens with project summary, room images, budget
- **Edge:** No visualizations yet → "Generate your first visualization" prompt
- **Edge:** Very different aspect ratios between original and visualization → handled gracefully

### 9. Verification Criteria
- [ ] Before/after slider works with touch and mouse
- [ ] Drag handle moves smoothly (60fps)
- [ ] Pinch-zoom functional on mobile
- [ ] Side-by-side toggle works
- [ ] Visualization gallery shows all versions
- [ ] Image download produces valid file
- [ ] PDF export includes rooms, images, budget
- [ ] Comparison page accessible from editor and room detail

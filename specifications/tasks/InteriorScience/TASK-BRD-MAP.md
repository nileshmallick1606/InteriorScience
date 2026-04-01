# Task → BRD Requirement Mapping — InteriorScience MVP

## Traceability Matrix

| Task | BRD Features Covered | TRD Design Constraints | User Stories |
|------|---------------------|----------------------|--------------|
| Task-001 | — (infrastructure) | DC-12, DC-13, DC-14 | — |
| Task-002 | — (data model) | DC-7, DC-9, DC-10, DC-11 | — |
| Task-003 | F1 (Registration & Profiles) | DC-14 | — |
| Task-004 | F4 (Photo Capture & Upload) | DC-2, DC-3, DC-5 | US1, US2, US11, US12 |
| Task-005 | — (infrastructure) | DC-1, DC-4, DC-6 | — |
| Task-006 | F1 (Registration & Profiles) | DC-7, DC-9 | US8 |
| Task-007 | F2 (Project Mgmt), F3 (Room Mgmt), F10 (Budget) | DC-8, DC-9 | US3, US5 |
| Task-008 | F5 (AI Segmentation), F6 (Visualization), F9 (Templates) | DC-1, DC-4, DC-10, DC-11 | US1, US2, US7, US9, US11, US12 |
| Task-009 | F5 (AI Room Segmentation) | DC-1, DC-6 | US1, US2, US11, US12 |
| Task-010 | F6 (Category-Based Visualization) | DC-1, DC-4, DC-10 | US1, US2, US4, US9, US11, US12 |
| Task-011 | F13 (Responsive Mobile-First UI) | DC-12, DC-13 | — |
| Task-012 | F1 (Registration & Profiles) | DC-13 | — |
| Task-013 | F2 (Project Mgmt), F3 (Room Mgmt) | DC-8, DC-13 | US3, US8 |
| Task-014 | F4 (Photo Capture & Upload) | DC-3, DC-13 | US1, US2, US11, US12 |
| Task-015 | F9 (Design Templates Library) | DC-13 | US7 |
| Task-016 | F6 (Visualization), F8 (Photo Editing Tools) | DC-1, DC-10, DC-11, DC-13 | US1, US2, US4, US9, US11, US12 |
| Task-017 | F7 (Before/After Comparison), F12 (Save & Export) | DC-10, DC-13 | US4 |
| Task-018 | F10 (Budget Tracking) | DC-13 | US5 |
| Task-019 | F11 (Sharing & Collaboration) | DC-8, DC-13 | US6, US10 |
| Task-020 | F13 (Responsive Mobile-First UI) | DC-12, DC-13 | — |

## Coverage Check — BRD Features

| BRD Feature | Covered By Tasks | Status |
|-------------|-----------------|--------|
| F1 — Registration & Profiles | Task-003, Task-006, Task-012 | Covered |
| F2 — Project Management | Task-007, Task-013 | Covered |
| F3 — Room Management | Task-007, Task-013 | Covered |
| F4 — Photo Capture & Upload | Task-004, Task-014 | Covered |
| F5 — AI Room Segmentation | Task-008, Task-009 | Covered |
| F6 — Category-Based Visualization | Task-008, Task-010, Task-016 | Covered |
| F7 — Before/After Comparison | Task-017 | Covered |
| F8 — Photo Editing Tools | Task-016 | Covered |
| F9 — Design Templates Library | Task-008, Task-015 | Covered |
| F10 — Budget Tracking | Task-007, Task-018 | Covered |
| F11 — Sharing & Collaboration | Task-007, Task-019 | Covered |
| F12 — Save & Export | Task-017 | Covered |
| F13 — Responsive Mobile-First UI | Task-011, Task-020 | Covered |

**All 13 MVP features covered. No gaps.**

## Coverage Check — Design Constraints

| Design Constraint | Covered By Tasks | Status |
|------------------|-----------------|--------|
| DC-1 (Async AI via BullMQ) | Task-005, Task-008, Task-009, Task-010, Task-016 | Covered |
| DC-2 (Photos in R2 before AI) | Task-004 | Covered |
| DC-3 (Resumable uploads) | Task-004, Task-014 | Covered |
| DC-4 (Priority queue + rate limit) | Task-005, Task-008 | Covered |
| DC-5 (EXIF strip + magic bytes) | Task-004 | Covered |
| DC-6 (App works without AI) | Task-005, Task-009 | Covered |
| DC-7 (Cascade delete) | Task-002, Task-006 | Covered |
| DC-8 (Project locking) | Task-007, Task-013, Task-019 | Covered |
| DC-9 (Tenant scoping / RLS) | Task-002, Task-006 | Covered |
| DC-10 (Model version + immutable viz) | Task-002, Task-008, Task-010, Task-016, Task-017 | Covered |
| DC-11 (Canvas state persistence) | Task-002, Task-008, Task-016 | Covered |
| DC-12 (Valid PWA) | Task-011, Task-020 | Covered |
| DC-13 (TTI <3s, bundle <500KB) | Task-011, Task-012-020 (all frontend) | Covered |
| DC-14 (Input validation) | Task-003, Task-001 (global validation pipe) | Covered |

**All 14 design constraints covered. No gaps.**

## Coverage Check — User Stories (P0 MVP)

| User Story | Covered By Tasks | Status |
|-----------|-----------------|--------|
| US1 (Photograph + wall visualization) | Task-004, Task-009, Task-010, Task-014, Task-016 | Covered |
| US2 (Bathroom visualization) | Task-004, Task-009, Task-010, Task-014, Task-016 | Covered |
| US3 (Create renovation project) | Task-007, Task-013 | Covered |
| US4 (Before/after comparison) | Task-016, Task-017 | Covered |
| US5 (Budget tracking) | Task-007, Task-018 | Covered |
| US6 (Share with family) | Task-019 | Covered |
| US7 (Browse templates) | Task-008, Task-015 | Covered |
| US8 (Architect: create client project) | Task-006, Task-007, Task-013 | Covered |
| US9 (Architect: generate visuals) | Task-008, Task-010, Task-016 | Covered |
| US10 (Architect: share with client) | Task-019 | Covered |
| US11 (Kitchen visualization) | Task-004, Task-009, Task-010, Task-014, Task-016 | Covered |
| US12 (Flooring visualization) | Task-004, Task-009, Task-010, Task-014, Task-016 | Covered |

**All 12 P0 user stories covered. No gaps.**

## Uncovered Requirements

None — all BRD features, design constraints, and P0 user stories are mapped to at least one task.

Post-MVP features (F14-F24, US13-US18) are explicitly excluded from this design as they are Phase 2/3.

# Progress Tracker — InteriorScience MVP

**BRD:** specifications/InteriorScience-PRD.md
**TRD:** specifications/InteriorScience-TRD.md
**Created:** 2026-04-01

## Task Progress

| Task | Title | Wave | Status | Started | Completed | Notes |
|------|-------|------|--------|---------|-----------|-------|
| Task-001 | Monorepo Scaffolding | 1 | Done | 2026-04-01 | 2026-04-01 | All files created, structure verified |
| Task-002 | Database Schema | 1 | Not Started | — | — | — |
| Task-003 | Auth Module | 2 | Not Started | — | — | Blocked by Task-001, Task-002 |
| Task-004 | File Storage Service | 2b | Not Started | — | — | Blocked by Task-001, Task-002, Task-005 |
| Task-005 | Queue & Real-Time Infra | 2 | Not Started | — | — | Blocked by Task-001, Task-002 |
| Task-006 | User & Organization API | 3 | Not Started | — | — | Blocked by Task-003 |
| Task-007 | Project & Room API | 3 | Not Started | — | — | Blocked by Task-003, Task-004 |
| Task-008 | Design & Visualization API | 3 | Not Started | — | — | Blocked by Task-003, Task-004, Task-005 |
| Task-009 | SAM Segmentation Worker | 4 | Not Started | — | — | Blocked by Task-004, Task-005 |
| Task-010 | SD Visualization Worker | 4 | Not Started | — | — | Blocked by Task-005, Task-004 |
| Task-011 | Next.js App Shell | 5 | Not Started | — | — | Blocked by Task-001 |
| Task-012 | Auth Pages & Dashboard | 5 | Not Started | — | — | Blocked by Task-003, Task-011 |
| Task-013 | Project & Room UI | 6 | Not Started | — | — | Blocked by Task-007, Task-012 |
| Task-014 | Photo Capture & Upload UI | 6b | Not Started | — | — | Blocked by Task-004, Task-012, Task-013 |
| Task-015 | Design Template Library UI | 6 | Not Started | — | — | Blocked by Task-008, Task-012 |
| Task-016 | Visualization Editor | 7 | Not Started | — | — | Blocked by Task-008, Task-009, Task-010, Task-014 |
| Task-017 | Before/After & Export | 7 | Not Started | — | — | Blocked by Task-016 |
| Task-018 | Budget Tracking UI | 8 | Not Started | — | — | Blocked by Task-007, Task-013 |
| Task-019 | Sharing & Collaboration UI | 8 | Not Started | — | — | Blocked by Task-007, Task-008, Task-013 |
| Task-020 | Onboarding, Seed & PWA | 9 | Not Started | — | — | Blocked by Task-013, Task-015, Task-016, Task-017 |

### Status Key
- **Not Started** — Task has not been picked up
- **In Progress** — Actively being implemented
- **Review** — Implementation complete, pending verification
- **Done** — Verified and complete
- **Blocked** — Waiting on dependency

## Summary

- Total tasks: 20
- Completed: 0 / 20
- Current blockers: Task-001 and Task-002 must be completed first (Wave 1 — no dependencies)

## Recommended Start

Begin with **Task-001** (Monorepo Scaffolding) and **Task-002** (Database Schema) in parallel — they have no dependencies and unblock everything else.

With 2 developers:
- **Dev 1:** Task-001 → Task-003 → Task-007 → Task-013 → Task-016 → Task-017 → Task-020
- **Dev 2:** Task-002 → Task-004 → Task-008 → Task-009/010 → Task-014 → Task-015 → Task-019

Frontend developer can start Task-011 (App Shell) as soon as Task-001 is done, working in parallel with backend development using mocked APIs.

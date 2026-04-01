# Task Dependencies — InteriorScience MVP

## Dependency Graph (ASCII)

```
Wave 1:  Task-001 (Monorepo)              Task-002 (DB Schema)
              │                                │
              ├──────────┬─────────────────────┤
              │          │                     │
Wave 2:  Task-003    Task-004             Task-005
         (Auth)     (Storage/R2)        (Queue/WS)
              │          │                     │
              ├──────────┼─────────────────────┤
              │          │                     │
Wave 3:  Task-006    Task-007             Task-008
         (User/Org)  (Project/Room)      (Design/Viz API)
                         │                     │
                         │               ┌─────┴──────┐
Wave 4:                  │          Task-009      Task-010
                         │          (SAM Worker)  (SD Worker)
                         │               │             │
Wave 5:  Task-011 ◄──── 001             │             │
         (App Shell)     │               │             │
              │          │               │             │
Wave 5:  Task-012 ◄──── 003             │             │
         (Auth/Dash)     │               │             │
              │          │               │             │
              ├──────────┼───────────────┼─────────────┤
Wave 6:  Task-013    Task-014        Task-015          │
         (Proj UI)   (Photo UI)     (Template UI)      │
              │          │               │             │
              ├──────────┼───────────────┼─────────────┤
Wave 7:       │     Task-016 ◄──── 008, 009, 010, 014 │
              │     (Viz Editor)                       │
              │          │                             │
Wave 7:       │     Task-017 ◄──── 016                 │
              │     (Compare/Export)                    │
              │                                        │
Wave 8:  Task-018    Task-019                          │
         (Budget UI) (Sharing UI)                      │
                                                       │
Wave 9:            Task-020 ◄──── 013, 015, 016, 017
                   (Onboarding/PWA)
```

## Dependency Matrix

| Task | Depends On | Blocks | Can Parallel With |
|------|-----------|--------|-------------------|
| Task-001 | — | 003,004,005,011 | Task-002 |
| Task-002 | — | 003,004,005 | Task-001 |
| Task-003 | 001,002 | 006,007,008,012 | Task-004, Task-005 |
| Task-004 | 001,002,005 | 007,008,009,010,014 | Task-003 |
| Task-005 | 001,002 | 008,009,010 | Task-003, Task-004 |
| Task-006 | 003 | — | Task-007, Task-008 |
| Task-007 | 003,004 | 013,018,019 | Task-006, Task-008 |
| Task-008 | 003,004,005 | 015,016 | Task-006, Task-007 |
| Task-009 | 004,005 | 016 | Task-010 |
| Task-010 | 005,004 | 016 | Task-009 |
| Task-011 | 001 | 012 | Task-003 thru 010 |
| Task-012 | 003,011 | 013,014,015 | Task-006 thru 010 |
| Task-013 | 007,012 | 018,019,020 | Task-014, Task-015 |
| Task-014 | 004,012,013 | 016 | Task-015 |
| Task-015 | 008,012 | 020 | Task-013, Task-014 |
| Task-016 | 008,009,010,014 | 017,020 | Task-015 |
| Task-017 | 016 | 020 | Task-018, Task-019 |
| Task-018 | 007,013 | — | Task-017, Task-019 |
| Task-019 | 007,008,013 | — | Task-017, Task-018 |
| Task-020 | 013,015,016,017 | — | Task-018, Task-019 |

## Execution Waves

| Wave | Tasks | Can Parallel | Duration Estimate |
|------|-------|-------------|-------------------|
| 1 | Task-001, Task-002 | Yes | — |
| 2a | Task-003, Task-005 | Yes | — |
| 2b | Task-004 | — | Depends on Task-005 (queue for auto-segmentation) |
| 3 | Task-006, Task-007, Task-008 | Yes | — |
| 4 | Task-009, Task-010 | Yes | — |
| 5 | Task-011, Task-012 | Partial (012 depends on 003 + 011) | — |
| 6a | Task-013, Task-015 | Yes | — |
| 6b | Task-014 | — | Depends on Task-013 (modifies room detail page) |
| 7 | Task-016, Task-017 | Sequential (017→016) | — |
| 8 | Task-018, Task-019 | Yes | — |
| 9 | Task-020 | — | — |

## Critical Path

The longest dependency chain (minimum sequential execution):

```
Task-001 → Task-003 → Task-008 → Task-016 → Task-017 → Task-020
  (or)
Task-002 → Task-005 → Task-009 → Task-016 → Task-017 → Task-020
```

**Critical path length:** 6 tasks

Both paths converge at Task-016 (Visualization Editor), which is the most dependency-heavy task (depends on 4 tasks across 3 waves). This is the architectural bottleneck — all backend + AI must be ready before the core editor can be built.

**Parallelization opportunity:** With 2+ developers, Waves 1-4 (backend + AI) and Waves 5-6 (frontend shell + pages) can progress in parallel since frontend can use mocked APIs during development.

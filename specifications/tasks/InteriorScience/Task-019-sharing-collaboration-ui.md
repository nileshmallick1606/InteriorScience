# Task-019 — Sharing, Collaboration & Comments UI

## Status: Not Started
## Depends On: Task-007, Task-008, Task-013
## Blocked By: Task-007, Task-008, Task-013

### 1. Objective
- **What:** Implement project sharing (link generation, role assignment), collaboration features (project locking indicator, presence), comment system (add/view/delete comments on projects, rooms, designs), and notification display.
- **Before:** Sharing API exists but no frontend for sharing, comments, or collaboration.
- **After:** Users can share projects via link with role (viewer/editor), see who's online in a project, view lock status, add comments on rooms/designs/visualizations, and receive notifications.

### 2. Design Constraints
- **DC-8:** Lock indicator when another user is editing. Lock auto-release after 5 minutes.
- **PRD F11:** Share via link, roles (Owner/Editor/Viewer), real-time status via WebSocket, comments.
- WebSocket integration from Task-005 for real-time features.

### 3. Detailed Design

**Components:**
- `components/sharing/share-dialog.tsx` — Uses **Web Share API** (`navigator.share()`) as primary method — opens native Android share sheet (WhatsApp, Telegram, Instagram). Fallback: generate link with copy-to-clipboard. Role selector (Editor/Viewer), expiry toggle.
- `components/sharing/share-card-generator.tsx` — Generates beautiful shareable image card: before/after composite split image, room type + style label, InteriorScience watermark. Optimized for Instagram Stories (9:16) AND WhatsApp (square). OG meta tags on shared pages for rich previews.
- `components/sharing/member-management.tsx` — List members with roles, change role dropdown, remove button
- `components/collaboration/presence-indicator.tsx` — Shows avatars of users currently viewing project (via WebSocket)
- `components/collaboration/lock-banner.tsx` — "This project is being edited by [User]" banner, auto-dismisses on unlock
- `components/comments/comment-list.tsx` — Threaded comment list with user avatar, timestamp, delete button (own comments)
- `components/comments/comment-input.tsx` — Text input with submit button, character limit
- `components/comments/pin-comment.tsx` — **Visual pin comments** (Figma-style): tap on visualization to place a comment pin at (X,Y). Numbered markers visible on image. Tap pin → shows comment thread attached to that location. Enables precise visual feedback: "I don't like THIS tile corner"
- `components/notifications/notification-bell.tsx` — Bell icon with unread count badge
- `components/notifications/notification-dropdown.tsx` — Dropdown list of recent notifications

**WebSocket Integration:**
- Subscribe to `project:{projectId}` channel on project detail page
- Receive: `project:locked`, `project:unlocked`, `project:member-joined`, `comment:new`
- Show presence: emit `user:viewing` on join, listen for `users:online` broadcast

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/components/sharing/share-dialog.tsx | Share link dialog | Med |
| CREATE | apps/web/src/components/sharing/member-management.tsx | Member list/management | Med |
| CREATE | apps/web/src/components/collaboration/presence-indicator.tsx | Online users | Med |
| CREATE | apps/web/src/components/collaboration/lock-banner.tsx | Lock notification | Low |
| CREATE | apps/web/src/components/comments/comment-list.tsx | Comment display | Low |
| CREATE | apps/web/src/components/comments/comment-input.tsx | Comment input | Low |
| CREATE | apps/web/src/components/notifications/notification-bell.tsx | Notification icon | Low |
| CREATE | apps/web/src/components/notifications/notification-dropdown.tsx | Notification list | Low |
| CREATE | apps/web/src/hooks/use-comments.ts | Comment query hooks | Low |
| CREATE | apps/web/src/hooks/use-notifications.ts | Notification hooks | Low |
| CREATE | apps/web/src/hooks/use-presence.ts | WebSocket presence hook | Med |
| MODIFY | apps/web/src/app/(main)/projects/[id]/page.tsx | Add sharing, presence, lock, comments | Med |
| MODIFY | apps/web/src/components/layout/top-bar.tsx | Add notification bell | Low |
| MODIFY | apps/web/src/messages/en.json | Add sharing/comment strings | Low |

### 5. Dependency & Reference Check
- [ ] ShareLink, Comment, Notification API endpoints from Tasks 007/008
- [ ] WebSocket provider from Task-011
- [ ] Project detail page from Task-013

### 6. Implementation Plan

**Step 1:** Create share dialog with link generation (POST /projects/:id/share), role selector, copy-to-clipboard.

**Step 2:** Create member management component (list + role change + remove).

**Step 3:** Create presence indicator using WebSocket subscription.

**Step 4:** Create lock banner that listens to WebSocket `project:locked/unlocked` events.

**Step 5:** Create comment list and input. Comments scoped to project, optionally filtered by room/design.

**Step 6:** Create notification bell with unread count and dropdown list.

**Step 7:** Integrate all components into project detail page and top bar.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| WebSocket disconnect causes stale presence | Med | Timeout users after 60s without heartbeat. Reconnect auto-refreshes presence. |
| Share link security (guessable tokens) | Med | Use crypto.randomUUID() for tokens. Tokens are long (36 chars). Optional expiry. |

### 8. Testing Strategy
- **Integration:** Generate share link → open in incognito → see project as viewer
- **Integration:** Add comment → appears in list → delete own comment
- **Integration:** Two users on same project → presence shows both
- **Edge:** Share link expired → show "Link expired" message
- **Edge:** Lock by another user → editing disabled, banner shown

### 9. Verification Criteria
- [ ] Share link generation with role selection
- [ ] Share link opens project with correct permissions
- [ ] Member list shows all project members with roles
- [ ] Presence indicator shows online users via WebSocket
- [ ] Lock banner appears when project locked by another user
- [ ] Comments: add, view, delete (own) work
- [ ] Notification bell shows unread count
- [ ] Notification dropdown lists recent notifications

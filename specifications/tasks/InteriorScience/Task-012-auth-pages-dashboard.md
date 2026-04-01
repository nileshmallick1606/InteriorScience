# Task-012 — Auth Pages & Dashboard

## Status: Not Started
## Depends On: Task-003, Task-011
## Blocked By: Task-003, Task-011

### 1. Objective
- **What:** Implement login, registration, Google OAuth flow, email verification, profile setup pages, and the dashboard (home page) with empty and populated states.
- **Before:** App shell with navigation but no functional pages.
- **After:** Users can register (email or Google), login, verify email, set profile type (homeowner/architect), and land on a dashboard showing their projects, recent activity, and quick action CTAs.

### 2. Design Constraints
- **DC-13:** Pages must load <3s on 4G. Use skeleton loaders during data fetch.
- **PRD E2 (Edge Case):** New user sees guided onboarding: "Try it now" CTA with demo room, empty state screens with clear prompts, sample project pre-loaded.
- **PRD UI:** Mobile-first, touch-friendly forms, Material Design 3 inputs.
- i18n: All strings via next-intl message keys.

### 3. Detailed Design

**Auth Pages:**
- `(auth)/login/page.tsx` — Email + password form, Google OAuth button, "Create account" link. On success: store tokens in Zustand, redirect to dashboard.
- `(auth)/register/page.tsx` — Name, email, password, profile type (Homeowner / Architect Individual / Architect Organization). Google OAuth alternative. On success: send verification email, show "check your email" page.
- `(auth)/verify-email/page.tsx` — Handles email verification token from URL. Shows success/error state.
- `(auth)/profile-setup/page.tsx` — First-time setup after Google OAuth (select profile type, set name if not from Google).

**Dashboard Page:**
- `(main)/page.tsx` — Home / Dashboard

**Zero-Friction "Try It Now" Flow (PRE-registration):**
- Landing/login page has hero CTA: "See Your Room Transformed — No Signup Required"
- Tap → opens camera/gallery picker (no auth needed)
- User captures/uploads ONE photo → auto-segment → show 3 AI style options (Modern, Classic, Minimalist)
- Before/after slider shown within 60 seconds of opening app
- THEN prompt: "Love it? Create a free account to save and keep going"
- Anonymous session stored in localStorage; converts to real account seamlessly on registration
- This is the #1 conversion lever — value BEFORE commitment

**Empty State (new user, post-registration):**
- Welcome message with user's name
- If converted from anonymous try: "Your visualization is saved! Create a project to continue"
- "Create your first project" large CTA card with illustration
- 3-step onboarding tips: 1) Create project, 2) Add rooms & photos, 3) Visualize changes

**Populated State:**
- **Discover tab** — Masonry grid of public before/after transformations shared by community (opt-in). Each card: mini before/after slider, room type badge, style tag, like count. "Save to Inspiration Board" action.
- Recent projects grid (cards with thumbnail, name, status, last modified)
- Quick stats: total projects, rooms visualized, designs created
- Quick actions bar: "New Project", "Capture Room", "Browse Templates"
- Recent activity feed: "You created a design for Kitchen", "Visualization completed"

**API Integration:**
- Login/Register: call auth API endpoints (Task-003)
- Dashboard data: GET /projects (recent, paginated), GET /users/me (stats)
- Use TanStack Query for data fetching with skeleton loaders

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/app/(auth)/login/page.tsx | Login page | Med |
| CREATE | apps/web/src/app/(auth)/register/page.tsx | Registration page | Med |
| CREATE | apps/web/src/app/(auth)/verify-email/page.tsx | Email verification | Low |
| CREATE | apps/web/src/app/(auth)/profile-setup/page.tsx | Profile type selection | Low |
| MODIFY | apps/web/src/app/(main)/page.tsx | Dashboard with empty/populated states | Med |
| CREATE | apps/web/src/components/auth/login-form.tsx | Login form component | Med |
| CREATE | apps/web/src/components/auth/register-form.tsx | Register form component | Med |
| CREATE | apps/web/src/components/auth/google-auth-button.tsx | Google OAuth button | Low |
| CREATE | apps/web/src/components/dashboard/project-card.tsx | Project card for grid | Low |
| CREATE | apps/web/src/components/dashboard/quick-stats.tsx | Stats summary | Low |
| CREATE | apps/web/src/components/dashboard/activity-feed.tsx | Recent activity list | Low |
| CREATE | apps/web/src/components/dashboard/onboarding-tips.tsx | New user tips | Low |
| CREATE | apps/web/src/hooks/use-projects.ts | TanStack Query hook for projects | Low |
| MODIFY | apps/web/src/messages/en.json | Add auth + dashboard strings | Low |

### 5. Dependency & Reference Check
- [ ] Auth API endpoints available (Task-003)
- [ ] App shell and UI components available (Task-011)
- [ ] Auth store (Zustand) from Task-011
- [ ] API client from Task-011
- [ ] TanStack Query provider from Task-011

### 6. Implementation Plan

**Step 0 (Anonymous Try Flow):** On landing page "Try" CTA: call POST /auth/anonymous → receive limited-scope anonymous JWT → store in Zustand auth store → open camera/gallery (Task-014 capture flow). On registration: if anonymous JWT present, call POST /auth/anonymous/convert to migrate photo/visualization to new account.

**Step 1:** Create login form component with email/password fields + validation + Google OAuth button. On submit: call POST /auth/login, store tokens, redirect.

**Step 2:** Create register form with profile type selector. On submit: call POST /auth/register, show verification email sent message.

**Step 3:** Create email verification page that reads token from URL params, calls POST /auth/verify-email.

**Step 4:** Create profile setup page for Google OAuth users (select profile type on first login).

**Step 5:** Create dashboard page with conditional rendering: check if user has projects (TanStack Query). Empty state → onboarding UI. Populated → project grid + stats + activity.

**Step 6:** Create project card component (thumbnail, name, status badge, last modified, room count).

**Step 7:** Add all strings to en.json messages file.

**Step 8:** Add route protection middleware: redirect unauthenticated users to /login, redirect authenticated users away from /login.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Google OAuth popup blocked on mobile browsers | Med | Use redirect flow (not popup) for mobile. Detect mobile and switch OAuth mode. |
| Form validation UX poor on mobile keyboards | Low | Use appropriate input types (email, password). Auto-focus first field. Show inline validation errors. |

### 8. Testing Strategy
- **Integration:** Register → verify email → login → see dashboard
- **Integration:** Google OAuth → profile setup → dashboard
- **Visual:** Empty state renders onboarding tips for new user
- **Visual:** Populated state shows project cards with correct data
- **Edge:** Invalid login → error message shown
- **Edge:** Expired verification token → error with resend option
- **Edge:** Back navigation from dashboard doesn't go to login

### 9. Verification Criteria
- [ ] Email registration creates account and shows verification prompt
- [ ] Email login works and redirects to dashboard
- [ ] Google OAuth flow completes and stores tokens
- [ ] Profile setup page shown for first-time Google users
- [ ] Dashboard empty state renders for new users
- [ ] Dashboard populated state shows projects for returning users
- [ ] Route protection: unauthenticated → /login redirect
- [ ] Skeleton loaders shown during data fetch
- [ ] All text from i18n messages (no hardcoded strings)

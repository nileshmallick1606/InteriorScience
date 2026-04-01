# Task-020 — Onboarding, Seed Data & PWA Finalization

## Status: Not Started
## Depends On: Task-013, Task-015, Task-016, Task-017
## Blocked By: Task-013, Task-015, Task-016, Task-017

### 1. Objective
- **What:** Implement guided onboarding flow for new users, populate seed data (demo project, sample templates, system admin), finalize PWA configuration for Lighthouse audit, and prepare TWA configuration for Play Store.
- **Before:** All features functional but no onboarding, empty template library, PWA not fully audited.
- **After:** New users see an engaging onboarding experience, template library has seed content, demo project available, PWA passes Lighthouse audit (>90), and TWA configuration ready for Play Store submission.

### 2. Design Constraints
- **DC-12:** PWA must pass Lighthouse audit with score >90.
- **DC-13:** Time to Interactive <3s on 4G.
- **PRD E2:** Guided onboarding, "Try it now" CTA, sample project pre-loaded.
- **PRD Release:** TWA for Play Store listing.

### 3. Detailed Design

**Onboarding Flow:**
- `components/onboarding/onboarding-wizard.tsx` — Multi-step wizard (3 steps):
  1. "Welcome to InteriorScience" — value proposition + profile type confirmation
  2. "See it in action" — interactive demo: pre-loaded room photo → tap to see before/after
  3. "Create your first project" — CTA to create project or explore templates
- Show on first login (check user.preferences.onboardingComplete flag)
- Skip option available
- Mark complete in user preferences after finishing or skipping

**Seed Data (prisma/seed.ts):**
- 1 Platform Admin user (admin@interiorscience.app)
- 1 Demo Homeowner (demo@interiorscience.app) with:
  - 1 Demo Project ("Sample Flat Renovation") with:
    - 3 Rooms (Living Room, Bathroom, Kitchen) with sample photos and pre-generated visualizations
- 15-20 System Templates:
  - Bathroom: Modern Minimalist, Classic White, Industrial, Spa-Inspired
  - Kitchen: Contemporary, Rustic, Modular, Open-Concept
  - Living Room: Scandinavian, Mid-Century Modern, Minimalist, Cozy Traditional
  - Bedroom: Modern, Classic, Boho, Zen
  - Each with thumbnail image, description, tags, canvas state JSON

**Sample Photos:**
- 5-8 royalty-free room photos (sourced from Unsplash/Pexels — attribution documented)
- Pre-processed: WebP format, 1024px max
- Stored in R2 during seed script execution (or bundled as static assets for dev)

**PWA Finalization:**
- Verify manifest.json: name, short_name, icons (192px + 512px), theme_color, background_color, display: standalone, start_url, scope
- Verify service worker: app shell caching, offline fallback page
- Create offline fallback page: "You're offline — previously viewed projects available below"
- Add maskable icon variant (for Android adaptive icons)
- Lighthouse audit: run and fix any issues to achieve >90 PWA score

**TWA Configuration:**
- Create `twa-manifest.json` for Bubblewrap or pwabuilder
- Configure: package name (com.interiorscience.app), signing key, splash screen, icons
- Document Play Store listing metadata (title, description, screenshots, category)
- Not actually published — configuration ready for when domain is live

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/web/src/components/onboarding/onboarding-wizard.tsx | Onboarding wizard | Med |
| CREATE | apps/web/src/components/onboarding/demo-visualization.tsx | Interactive demo | Med |
| CREATE | apps/web/src/app/(main)/offline/page.tsx | Offline fallback page | Low |
| MODIFY | prisma/seed.ts | Complete seed data (users, project, rooms, templates) | Med |
| CREATE | prisma/seed-data/ | Sample photos and template thumbnails | Low |
| MODIFY | apps/web/public/manifest.json | Complete PWA manifest with all icons | Low |
| CREATE | apps/web/public/icons/ | PWA icons (192, 512, maskable) | Low |
| CREATE | twa-manifest.json | TWA configuration for Play Store | Low |
| MODIFY | apps/web/next.config.js | Service worker offline fallback config | Low |
| MODIFY | apps/web/src/app/(main)/page.tsx | Show onboarding wizard for new users | Low |
| MODIFY | apps/web/src/messages/en.json | Add onboarding strings | Low |

### 5. Dependency & Reference Check
- [ ] All feature pages functional (Tasks 013-019)
- [ ] Seed script structure from Task-002
- [ ] PWA config from Task-011
- [ ] R2 storage service from Task-004 (for seed photo upload)
- [ ] Bubblewrap or PWABuilder CLI for TWA (npm package)

### 6. Implementation Plan

**Step 1:** Create onboarding wizard component with 3 steps. Include interactive demo (pre-loaded before/after comparison). Store completion flag in user preferences.

**Step 2:** Source royalty-free room photos. Process to WebP, 1024px. Place in prisma/seed-data/.

**Step 3:** Complete seed.ts: create admin user, demo user, demo project with rooms, sample templates with canvas states. Upload seed photos to R2 (or use static files for dev).

**Step 4:** Finalize PWA manifest: add all icon sizes, maskable variant, complete metadata.

**Step 5:** Create offline fallback page. Configure service worker to serve it when offline and page not cached.

**Step 6:** Run Lighthouse PWA audit. Fix any issues (missing icons, manifest fields, service worker behavior).

**Step 7:** Create TWA manifest with package name, icons, splash screen config. Document Play Store listing metadata.

**Step 8:** Integrate onboarding wizard into dashboard page (show on first login).

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Seed data photos subject to copyright | Med | Use only Unsplash/Pexels licensed photos (free for commercial use). Document attribution. |
| Lighthouse PWA score <90 due to performance | Med | Optimize: preload critical resources, minimize JS, compress images. Focus on PWA-specific criteria (manifest, SW, offline). |
| TWA build fails with unsigned app | Low | TWA config is preparation only — not actually built until domain is live and Play Store account created. |

### 8. Testing Strategy
- **Integration:** New user registers → sees onboarding wizard → completes → dashboard shown
- **Integration:** Seed script runs → demo project visible for demo user → templates in library
- **Audit:** Lighthouse PWA score >90
- **Audit:** Lighthouse Accessibility score >90
- **Edge:** Skip onboarding → dashboard shown, onboarding not shown again
- **Edge:** Offline access → fallback page shown

### 9. Verification Criteria
- [ ] Onboarding wizard renders for new users
- [ ] Demo visualization works in onboarding
- [ ] Skip button works and persists preference
- [ ] Seed script creates admin, demo user, project, rooms, templates
- [ ] 15+ templates visible in library after seeding
- [ ] PWA manifest complete with all required fields
- [ ] PWA icons available (192, 512, maskable)
- [ ] Offline fallback page served when offline
- [ ] Lighthouse PWA score >90
- [ ] TWA manifest created (ready for Play Store build)
- [ ] Service worker caches app shell and static assets

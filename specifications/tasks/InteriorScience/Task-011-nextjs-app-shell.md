# Task-011 — Next.js App Shell & PWA Configuration

## Status: Not Started
## Depends On: Task-001
## Blocked By: Task-001

### 1. Objective
- **What:** Build the Next.js application shell: PWA configuration, service worker, Material Design 3 theme via Tailwind, responsive layout, bottom tab navigation, auth context provider, API client setup, and core UI components.
- **Before:** Next.js placeholder with a single page.
- **After:** Complete app shell with authenticated/unauthenticated layouts, bottom navigation (Home, Projects, Capture, Library, Profile), responsive design for 360px-1024px+, PWA installable on Android, Zustand stores, TanStack Query provider, and reusable UI component library (buttons, cards, modals, inputs).

### 2. Design Constraints
- **DC-12:** Must be valid PWA: service worker, web app manifest, installable on Android. Lighthouse PWA score >90.
- **DC-13:** Time to Interactive <3 seconds on 4G. Bundle <500KB gzipped initial load.
- **PRD UI/UX:** Material Design 3 aesthetic. Bottom tab bar. Mobile-first (360px primary). WCAG 2.1 AA.
- i18n-ready architecture via next-intl (English only for MVP, but string keys, not hardcoded text).

### 3. Detailed Design

**App Structure:**
```
apps/web/src/
├── app/
│   ├── layout.tsx              # Root layout (providers, metadata)
│   ├── (auth)/                 # Unauthenticated routes group
│   │   ├── login/page.tsx
│   │   ├── register/page.tsx
│   │   └── layout.tsx          # Auth layout (centered card)
│   ├── (main)/                 # Authenticated routes group
│   │   ├── layout.tsx          # Main layout (bottom nav + top bar)
│   │   ├── page.tsx            # Dashboard / Home
│   │   ├── projects/
│   │   ├── capture/
│   │   ├── library/
│   │   └── profile/
│   └── globals.css
├── components/
│   ├── ui/                     # Base UI components (shadcn/ui style)
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── input.tsx
│   │   ├── dialog.tsx
│   │   ├── dropdown-menu.tsx
│   │   ├── tabs.tsx
│   │   ├── avatar.tsx
│   │   ├── badge.tsx
│   │   ├── skeleton.tsx
│   │   └── toast.tsx
│   ├── layout/
│   │   ├── bottom-nav.tsx      # Bottom tab navigation
│   │   ├── top-bar.tsx         # Contextual top app bar
│   │   ├── sidebar.tsx         # Desktop sidebar (tablet+)
│   │   └── page-container.tsx  # Responsive page wrapper
│   └── common/
│       ├── loading-spinner.tsx
│       ├── empty-state.tsx
│       ├── error-boundary.tsx
│       └── image-with-fallback.tsx
├── lib/
│   ├── api-client.ts           # Fetch wrapper with auth token injection
│   ├── auth-context.tsx        # Auth state (user, tokens, login/logout)
│   ├── query-provider.tsx      # TanStack Query provider
│   ├── socket-provider.tsx     # Socket.IO connection provider
│   ├── utils.ts                # cn() classname merge, formatCurrency, etc.
│   ├── motion.ts               # Shared animation constants (framer-motion): MD3 easing, durations, spring configs
│   └── haptics.ts              # Navigator.vibrate wrappers: light tap (nav), medium (capture), success (viz complete)
├── stores/
│   ├── auth.store.ts           # Zustand: user state, token management
│   └── ui.store.ts             # Zustand: sidebar open, theme, navigation
├── hooks/
│   ├── use-auth.ts             # Auth hook (login, logout, refresh)
│   ├── use-socket.ts           # WebSocket hook
│   └── use-media-query.ts      # Responsive breakpoint hook
├── styles/
│   └── theme.ts                # MD3 color tokens, typography scale
└── messages/
    └── en.json                 # i18n strings (English)
```

**Tailwind MD3 Theme:**
- Primary: Deep blue (#1a73e8), Surface: #FAFAFA, On-Surface: #1C1B1F
- Typography: Inter (body), heading scale per MD3
- Border radius: 12px (MD3 medium), 28px (MD3 full/pills)
- Elevation: shadow scale matching MD3 levels
- Dark mode: prepared but not active for MVP

**Bottom Navigation:**
- 5 tabs: Home (icon: home), Projects (folder), Capture (camera, FAB-style center), Library (grid), Profile (person)
- Active state: filled icon + label + primary color
- Fixed bottom position on mobile, hidden on desktop (replaced by sidebar)

**API Client:**
- Fetch wrapper that injects Authorization: Bearer token from Zustand store
- Auto-refresh on 401 (call /auth/refresh, retry original request)
- Base URL from NEXT_PUBLIC_API_URL env var

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| MODIFY | apps/web/src/app/layout.tsx | Root layout with providers | Med |
| CREATE | apps/web/src/app/(auth)/layout.tsx | Auth layout | Low |
| CREATE | apps/web/src/app/(main)/layout.tsx | Main layout with bottom nav | Med |
| CREATE | apps/web/src/app/(main)/page.tsx | Dashboard placeholder | Low |
| CREATE | apps/web/src/components/ui/*.tsx | 10 base UI components | Med |
| CREATE | apps/web/src/components/layout/*.tsx | Navigation components | Med |
| CREATE | apps/web/src/components/common/*.tsx | Common components | Low |
| CREATE | apps/web/src/lib/*.ts | API client, providers, utils | Med |
| CREATE | apps/web/src/stores/*.ts | Zustand stores | Low |
| CREATE | apps/web/src/hooks/*.ts | Custom hooks | Low |
| CREATE | apps/web/src/styles/theme.ts | MD3 theme tokens | Low |
| CREATE | apps/web/src/messages/en.json | i18n strings | Low |
| MODIFY | apps/web/tailwind.config.ts | MD3 theme extension | Low |
| MODIFY | apps/web/public/manifest.json | Complete PWA manifest | Low |
| MODIFY | apps/web/next.config.js | PWA, i18n config | Med |
| MODIFY | apps/web/package.json | Add zustand, @tanstack/react-query, socket.io-client, next-intl, shadcn deps | Low |

### 5. Dependency & Reference Check
- [ ] zustand, @tanstack/react-query installed
- [ ] socket.io-client installed
- [ ] next-intl installed
- [ ] @radix-ui/* components installed (for shadcn/ui base)
- [ ] class-variance-authority, clsx, tailwind-merge installed (for cn())
- [ ] lucide-react installed (icons)
- [ ] NEXT_PUBLIC_API_URL env var configured

### 6. Implementation Plan

**Step 1:** Install all frontend dependencies.

**Step 2:** Configure Tailwind with MD3 theme (custom colors, typography, border-radius, shadows).

**Step 3:** Create base UI components (button, card, input, dialog, etc.) following shadcn/ui patterns — copy-paste, no import dependency.

**Step 4:** Create layout components: bottom-nav with 5 tabs, top-bar with breadcrumbs, page-container with responsive padding.

**Step 5:** Create auth store (Zustand) and API client with token management and auto-refresh.

**Step 6:** Create TanStack Query provider and Socket.IO provider.

**Step 7:** Set up route groups: (auth) for login/register, (main) for authenticated pages with bottom nav.

**Step 8:** Configure PWA: manifest.json (name, icons, theme_color, display: standalone), service worker via next-pwa.

**Step 9:** Set up next-intl with en.json messages file. Wrap app in IntlProvider.

**Step 10:** Create common components (loading, empty-state, error-boundary).

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Bundle size exceeds 500KB with all UI components | Med | Use dynamic imports for heavy components (Fabric.js, Socket.IO). Tree-shake Radix UI. Monitor with @next/bundle-analyzer. |
| Service worker caching stale content | Med | Use network-first strategy for API calls. Version service worker with build hash. |
| Bottom nav overlaps content on short screens | Low | Add bottom padding equal to nav height. Test on 360px viewport. |

### 8. Testing Strategy
- **Visual:** Bottom nav renders on mobile, sidebar on desktop
- **Visual:** MD3 theme colors and typography applied correctly
- **Unit:** Auth store manages tokens (set, clear, refresh)
- **Unit:** API client injects auth header, retries on 401
- **Integration:** PWA installable on Chrome Android (Lighthouse audit)
- **Edge:** Offline access shows cached shell (not blank page)
- **Edge:** 360px viewport — no horizontal scroll, all elements accessible

### 9. Verification Criteria
- [ ] Bottom navigation renders with 5 tabs on mobile
- [ ] Desktop layout shows sidebar instead of bottom nav
- [ ] MD3 theme applied (colors, typography, border-radius)
- [ ] Auth store manages login/logout state
- [ ] API client injects Bearer token and handles 401 refresh
- [ ] TanStack Query provider wraps all routes
- [ ] Socket.IO provider establishes connection
- [ ] PWA manifest valid (Lighthouse PWA score >90)
- [ ] Service worker caches app shell
- [ ] i18n strings used (no hardcoded English text in components)
- [ ] WCAG 2.1 AA: touch targets 48px, contrast 4.5:1
- [ ] Bundle size <500KB gzipped (initial load)

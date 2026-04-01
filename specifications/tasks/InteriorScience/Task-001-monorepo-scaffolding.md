# Task-001 — Monorepo Scaffolding & Dev Environment

## Status: Not Started
## Depends On: None
## Blocked By: None

### 1. Objective
- **What:** Set up the monorepo structure with npm workspaces, configure Next.js frontend, NestJS backend, shared packages, Docker Compose for local development, and dev tooling (ESLint, Prettier, TypeScript).
- **Before:** Empty repository with only specifications/ folder.
- **After:** A working monorepo where `docker compose up` starts PostgreSQL, Redis, frontend (:3000), and API (:4000) with hot-reload. All packages compile and lint passes.

### 2. Design Constraints
- **DC-12:** Application must be a valid PWA — configure Next.js with next-pwa, web app manifest, and service worker stub.
- **DC-13:** Bundle size <500KB gzipped for initial load — configure Next.js with bundle analyzer.
- **DC-14:** ESLint + Prettier enforced across all packages.
- Full TypeScript stack with strict mode enabled.
- AI Worker is Python — separate Docker container, not part of npm workspaces.

### 3. Detailed Design

**Monorepo Structure:**
```
/
├── apps/
│   ├── web/                    # Next.js 14+ frontend (PWA)
│   │   ├── src/
│   │   │   ├── app/            # App Router
│   │   │   ├── components/     # Shared UI components
│   │   │   ├── lib/            # Utilities, API client
│   │   │   └── styles/         # Tailwind config
│   │   ├── public/             # Static assets, manifest
│   │   ├── next.config.js
│   │   ├── tailwind.config.ts
│   │   ├── tsconfig.json
│   │   └── package.json
│   ├── api/                    # NestJS backend
│   │   ├── src/
│   │   │   ├── modules/        # Feature modules
│   │   │   ├── common/         # Guards, filters, interceptors
│   │   │   ├── config/         # Environment config
│   │   │   ├── main.ts
│   │   │   └── app.module.ts
│   │   ├── tsconfig.json
│   │   └── package.json
│   └── ai-worker/              # Python AI worker
│       ├── worker/
│       │   ├── __init__.py
│       │   ├── main.py
│       │   └── config.py
│       ├── requirements.txt
│       └── Dockerfile
├── packages/
│   └── shared/                 # Shared TypeScript types & constants
│       ├── src/
│       │   ├── types/          # DTOs, enums, interfaces
│       │   ├── constants/      # Shared constants (room types, categories)
│       │   └── index.ts
│       ├── tsconfig.json
│       └── package.json
├── prisma/
│   ├── schema.prisma
│   └── migrations/
├── docker-compose.yml          # Dev environment
├── docker-compose.prod.yml     # Production config (later)
├── .eslintrc.js
├── .prettierrc
├── tsconfig.base.json
├── package.json                # Root workspace config
└── .env.example
```

**Docker Compose (dev):**
- `postgres`: PostgreSQL 16, port 5432, persistent volume
- `redis`: Redis 7, port 6379
- `api`: NestJS dev server with hot-reload (volume mount), port 4000
- `web`: Next.js dev server with hot-reload (volume mount), port 3000
- `ai-worker`: Python worker (placeholder — actual model loading in Task-009/010)

**Key configurations:**
- `package.json` root: npm workspaces pointing to `apps/*` and `packages/*`
- `tsconfig.base.json`: strict mode, paths for `@interiorscience/shared`
- `.env.example`: DATABASE_URL, REDIS_URL, R2 credentials, JWT_SECRET, GOOGLE_OAUTH keys
- Next.js: App Router, Tailwind CSS, next-pwa plugin, bundle analyzer
- NestJS: ConfigModule with .env validation, CORS for localhost:3000

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | package.json | Root workspace config | Low |
| CREATE | tsconfig.base.json | Base TypeScript config | Low |
| CREATE | .eslintrc.js | Shared ESLint config | Low |
| CREATE | .prettierrc | Prettier config | Low |
| CREATE | .env.example | Environment variable template | Low |
| CREATE | docker-compose.yml | Dev environment services | Med |
| CREATE | apps/web/package.json | Next.js dependencies | Low |
| CREATE | apps/web/next.config.js | Next.js + PWA config | Med |
| CREATE | apps/web/tailwind.config.ts | Tailwind + MD3 theme | Low |
| CREATE | apps/web/tsconfig.json | Frontend TypeScript config | Low |
| CREATE | apps/web/src/app/layout.tsx | Root layout with providers | Low |
| CREATE | apps/web/src/app/page.tsx | Home page placeholder | Low |
| CREATE | apps/web/public/manifest.json | PWA manifest | Low |
| CREATE | apps/api/package.json | NestJS dependencies | Low |
| CREATE | apps/api/src/main.ts | NestJS bootstrap | Low |
| CREATE | apps/api/src/app.module.ts | Root module | Low |
| CREATE | apps/api/tsconfig.json | Backend TypeScript config | Low |
| CREATE | apps/ai-worker/requirements.txt | Python dependencies placeholder | Low |
| CREATE | apps/ai-worker/Dockerfile | AI worker container | Low |
| CREATE | apps/ai-worker/worker/main.py | Worker entry point placeholder | Low |
| CREATE | packages/shared/package.json | Shared package config | Low |
| CREATE | packages/shared/src/index.ts | Shared exports | Low |
| CREATE | packages/shared/tsconfig.json | Shared TypeScript config | Low |
| CREATE | .gitignore | Git ignore rules | Low |

### 5. Dependency & Reference Check

#### npm Dependencies (key packages)
- **Root:** typescript, eslint, prettier, eslint-config-prettier
- **apps/web:** next, react, react-dom, tailwindcss, @tailwindcss/postcss, next-pwa, @next/bundle-analyzer
- **apps/api:** @nestjs/core, @nestjs/common, @nestjs/platform-express, @nestjs/config, reflect-metadata, rxjs
- **packages/shared:** typescript (devDependency only — types package)

#### Python Dependencies (ai-worker)
- bullmq (Python BullMQ client)
- Placeholder for torch, diffusers, segment-anything, onnxruntime (added in Tasks 009/010)

### 6. Implementation Plan

**Step 1:** Create root `package.json` with workspaces configuration
- File: `package.json`
- Action: CREATE
- Details: Set name "@interiorscience/root", private: true, workspaces: ["apps/*", "packages/*"]. Add dev scripts for running all services.

**Step 2:** Create base TypeScript config
- File: `tsconfig.base.json`
- Action: CREATE
- Details: strict: true, target: ES2022, module: NodeNext, paths alias for @interiorscience/shared.

**Step 3:** Create shared package
- File: `packages/shared/package.json`, `packages/shared/src/index.ts`, `packages/shared/tsconfig.json`
- Action: CREATE
- Details: Package named @interiorscience/shared. Export placeholder types (will be populated in Task-002 with Prisma-generated types). tsconfig extends base.

**Step 4:** Scaffold Next.js app
- File: `apps/web/*`
- Action: CREATE
- Details: Initialize Next.js 14+ with App Router. Configure Tailwind CSS with custom MD3-inspired theme (primary, secondary, surface colors). Add next-pwa plugin. Create root layout with metadata, viewport, theme-color. Create placeholder home page. Create PWA manifest.json.

**Step 5:** Scaffold NestJS app
- File: `apps/api/*`
- Action: CREATE
- Details: Initialize NestJS with ConfigModule (.env validation via Joi). Create main.ts with CORS config (allow localhost:3000). Create app.module.ts as root module. Add health check endpoint (GET /health).

**Step 6:** Create AI worker placeholder
- File: `apps/ai-worker/*`
- Action: CREATE
- Details: Create Python project structure. Dockerfile based on python:3.11-slim. requirements.txt with bullmq. main.py as placeholder that connects to Redis and listens for jobs.

**Step 7:** Create Docker Compose
- File: `docker-compose.yml`
- Action: CREATE
- Details: Define services: postgres (image: postgres:16, volume, env), redis (image: redis:7-alpine), web (build from apps/web, volume mount for hot-reload, depends_on: api), api (build from apps/api, volume mount, depends_on: postgres, redis), ai-worker (build from apps/ai-worker, depends_on: redis).

**Step 8:** Create dev tooling configs
- File: `.eslintrc.js`, `.prettierrc`, `.gitignore`, `.env.example`
- Action: CREATE
- Details: ESLint with TypeScript plugin + Prettier integration. Prettier with singleQuote, trailingComma: all, semi: true. Gitignore for node_modules, .next, dist, .env, __pycache__. .env.example with all required variables.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| npm workspace resolution issues between packages | Med | Use explicit workspace:* protocol for inter-package dependencies. Test cross-package imports early. |
| Docker Compose hot-reload not working on Windows | Med | Use Docker volumes with polling mode (CHOKIDAR_USEPOLLING=true for Next.js, --watch for NestJS). |
| Next.js + PWA configuration conflicts | Low | Use @ducanh2912/next-pwa (maintained fork). Test service worker registration in dev mode. |

### 8. Testing Strategy
- **Verify:** `npm install` at root succeeds without errors
- **Verify:** `npm run build` in each workspace succeeds
- **Verify:** `docker compose up` starts all 5 services without crashes
- **Verify:** `http://localhost:3000` serves Next.js page
- **Verify:** `http://localhost:4000/health` returns 200 OK
- **Verify:** ESLint passes on all files: `npm run lint`
- **Verify:** TypeScript strict compilation: `npm run typecheck`
- **Verify:** Shared package imports work from web and api apps

### 9. Verification Criteria
- [ ] npm install succeeds at root
- [ ] All TypeScript projects compile without errors
- [ ] Docker Compose starts all services (postgres, redis, web, api, ai-worker)
- [ ] Next.js serves at localhost:3000
- [ ] NestJS health endpoint responds at localhost:4000/health
- [ ] ESLint + Prettier pass across all packages
- [ ] Shared package (@interiorscience/shared) importable from web and api
- [ ] .env.example documents all required environment variables

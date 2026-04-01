# Task-003 — Authentication Module

## Status: Not Started
## Depends On: Task-001, Task-002
## Blocked By: Task-001, Task-002

### 1. Objective
- **What:** Implement complete authentication system: JWT access/refresh tokens, Google OAuth, email/password registration with verification, RBAC guards and decorators.
- **Before:** NestJS app with health endpoint only. Prisma schema with User and RefreshToken models.
- **After:** Working auth system with register, login, Google OAuth, token refresh, logout, email verification endpoints. RBAC guards (@Roles, @ProjectRole) available for all future modules.

### 2. Design Constraints
- **DC-14:** All endpoints must validate input via class-validator DTOs.
- **TRD Security:** Access token: 15 min expiry. Refresh token: 7 days, httpOnly cookie. bcrypt salt rounds = 12.
- **TRD Security:** Rate limiting: auth endpoints 10 req/min per IP.
- **TRD RBAC:** 6 platform roles (Free User → Platform Admin) + 3 project roles (Owner, Editor, Viewer).
- Google OAuth via Passport.js Google Strategy. No third-party auth service (no Firebase/Auth0).

### 3. Detailed Design

**NestJS Module:** `apps/api/src/modules/auth/`

**Files:**
- `auth.module.ts` — Module declaration, imports (JwtModule, PassportModule, UserModule)
- `auth.controller.ts` — REST endpoints for register, login, refresh, logout, google-auth, verify-email
- `auth.service.ts` — Business logic: password hashing, token generation, token validation, user lookup
- `strategies/jwt.strategy.ts` — Passport JWT strategy (extracts token from Authorization header)
- `strategies/google.strategy.ts` — Passport Google OAuth strategy
- `strategies/jwt-refresh.strategy.ts` — Passport strategy for refresh token (from httpOnly cookie)
- `guards/jwt-auth.guard.ts` — Protects routes requiring authentication
- `guards/roles.guard.ts` — Checks platform-level role (UserRole enum)
- `guards/project-role.guard.ts` — Checks project-level role (ProjectRole enum)
- `decorators/roles.decorator.ts` — @Roles(UserRole.ARCHITECT_INDIVIDUAL, ...) decorator
- `decorators/project-role.decorator.ts` — @ProjectRole(ProjectRole.EDITOR, ...) decorator
- `decorators/current-user.decorator.ts` — @CurrentUser() parameter decorator
- `dto/register.dto.ts` — email, password, name, role validation
- `dto/login.dto.ts` — email, password validation
- `interfaces/jwt-payload.interface.ts` — { sub: userId, role: UserRole, orgId?: string }

**Endpoints:**
- `POST /auth/register` — Create user, hash password, send verification email (via event — email service in later task)
- `POST /auth/login` — Validate credentials, return access token + set refresh token cookie
- `POST /auth/refresh` — Read refresh token from cookie, validate, return new access/refresh pair
- `POST /auth/logout` — Invalidate refresh token, clear cookie
- `GET /auth/google` — Redirect to Google OAuth consent screen
- `GET /auth/google/callback` — Handle Google callback, create/find user, return tokens
- `POST /auth/verify-email` — Verify email with token from email link
- `GET /auth/me` — Return current user profile (requires JWT)
- `POST /auth/anonymous` — Create anonymous session: generates AnonymousSession record, returns limited-scope JWT (scope: "anonymous", can upload 1 photo, trigger 1 visualization, view results only). Rate-limited: 1/IP/24h via Redis. Session expires in 24h.
- `POST /auth/anonymous/convert` — Convert anonymous session to real account: migrates photo, visualization, canvas state from AnonymousSession to new User's project. Deletes AnonymousSession. Called during registration if anonymous session JWT present.

**Token Flow:**
1. Login/Register → Generate access token (JWT, 15 min) + refresh token (opaque, stored in DB, 7 days)
2. Access token in Authorization: Bearer header
3. Refresh token in httpOnly, secure, sameSite cookie
4. On 401 → Client calls /auth/refresh → new token pair
5. Logout → Delete refresh token from DB + clear cookie

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/auth/auth.module.ts | Auth module declaration | Low |
| CREATE | apps/api/src/modules/auth/auth.controller.ts | Auth REST endpoints | Med |
| CREATE | apps/api/src/modules/auth/auth.service.ts | Auth business logic | Med |
| CREATE | apps/api/src/modules/auth/strategies/jwt.strategy.ts | JWT validation | Med |
| CREATE | apps/api/src/modules/auth/strategies/google.strategy.ts | Google OAuth | Med |
| CREATE | apps/api/src/modules/auth/strategies/jwt-refresh.strategy.ts | Refresh token validation | Med |
| CREATE | apps/api/src/modules/auth/guards/jwt-auth.guard.ts | Auth guard | Low |
| CREATE | apps/api/src/modules/auth/guards/roles.guard.ts | Platform role guard | Low |
| CREATE | apps/api/src/modules/auth/guards/project-role.guard.ts | Project role guard | Med |
| CREATE | apps/api/src/modules/auth/decorators/*.ts | Custom decorators (3 files) | Low |
| CREATE | apps/api/src/modules/auth/dto/*.ts | Request DTOs (2 files) | Low |
| CREATE | apps/api/src/modules/auth/interfaces/*.ts | JWT payload interface | Low |
| MODIFY | apps/api/src/app.module.ts | Import AuthModule | Low |
| MODIFY | apps/api/package.json | Add bcrypt, passport, @nestjs/jwt, @nestjs/passport, passport-jwt, passport-google-oauth20, class-validator, class-transformer | Low |

### 5. Dependency & Reference Check
- [ ] @nestjs/jwt, @nestjs/passport installed
- [ ] passport, passport-jwt, passport-google-oauth20 installed
- [ ] bcrypt (or bcryptjs for pure JS) installed
- [ ] class-validator, class-transformer installed
- [ ] JWT_SECRET in .env
- [ ] GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_CALLBACK_URL in .env
- [ ] User and RefreshToken Prisma models available (from Task-002)
- [ ] AuthModule imported in AppModule

### 6. Implementation Plan

**Step 1:** Install dependencies
- File: `apps/api/package.json`
- Action: MODIFY
- Details: Add all auth-related npm packages.

**Step 2:** Create JWT payload interface and DTOs
- Files: `interfaces/jwt-payload.interface.ts`, `dto/register.dto.ts`, `dto/login.dto.ts`
- Action: CREATE
- Details: Define JWT payload shape. DTOs with class-validator decorators (@IsEmail, @MinLength, @IsEnum).

**Step 3:** Create auth service
- File: `auth.service.ts`
- Action: CREATE
- Details: Methods: register(), login(), validateUser(), generateTokens(), refreshTokens(), logout(), validateGoogleUser(), verifyEmail(). Inject PrismaService. Use bcrypt for password hashing. Generate JWT via JwtService.

**Step 4:** Create Passport strategies
- Files: `strategies/jwt.strategy.ts`, `strategies/google.strategy.ts`, `strategies/jwt-refresh.strategy.ts`
- Action: CREATE
- Details: JWT strategy extracts from Bearer header, validates, attaches user to request. Google strategy handles OAuth flow. Refresh strategy extracts from cookie.

**Step 5:** Create guards and decorators
- Files: `guards/*.ts`, `decorators/*.ts`
- Action: CREATE
- Details: JwtAuthGuard wraps Passport JWT guard. RolesGuard checks @Roles metadata via Reflector. ProjectRoleGuard queries ProjectMember table for project-level access. @CurrentUser() extracts user from request.

**Step 6:** Create auth controller
- File: `auth.controller.ts`
- Action: CREATE
- Details: All 8 endpoints with appropriate guards, DTOs, and response formatting. Google OAuth routes use @UseGuards(AuthGuard('google')).

**Step 7:** Create and register auth module
- File: `auth.module.ts`
- Action: CREATE
- Details: Import JwtModule.registerAsync (async config from ConfigService), PassportModule. Export guards for global use.
- File: `apps/api/src/app.module.ts`
- Action: MODIFY
- Details: Import AuthModule. Add global validation pipe (class-validator). Add global rate limiting (ThrottlerModule).

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| JWT secret exposure in logs or error messages | High | Never log JWT secret. Use ConfigService (not process.env directly). Validate JWT_SECRET exists on startup. |
| Google OAuth callback URL mismatch between environments | Med | Use ConfigService for callback URL. Document per-environment Google Console setup. |
| Refresh token theft via XSS | Med | httpOnly + secure + sameSite=strict cookie. No refresh token in response body or localStorage. |
| bcrypt performance on CPU-constrained server | Low | bcrypt with 12 rounds takes ~250ms per hash. Acceptable for auth operations. |

### 8. Testing Strategy
- **Unit:** auth.service.register() creates user with hashed password
- **Unit:** auth.service.login() returns tokens for valid credentials, throws for invalid
- **Unit:** auth.service.refreshTokens() rotates tokens correctly
- **Unit:** RolesGuard blocks unauthorized roles, allows authorized
- **Unit:** ProjectRoleGuard checks project membership
- **Integration:** POST /auth/register → 201 with tokens
- **Integration:** POST /auth/login → 200 with tokens + cookie
- **Integration:** POST /auth/refresh → 200 with new tokens
- **Integration:** GET /auth/me with valid token → 200 with user data
- **Integration:** GET /auth/me without token → 401
- **Edge:** Duplicate email registration → 409 Conflict
- **Edge:** Expired access token → 401
- **Edge:** Expired refresh token → 401, clear cookie

### 9. Verification Criteria
- [ ] POST /auth/register creates user and returns access token
- [ ] POST /auth/login validates credentials and returns access + refresh tokens
- [ ] POST /auth/refresh rotates tokens (old refresh invalidated)
- [ ] POST /auth/logout clears refresh token
- [ ] GET /auth/me returns current user (requires valid JWT)
- [ ] @Roles guard blocks unauthorized platform roles
- [ ] @ProjectRole guard blocks unauthorized project roles
- [ ] Rate limiting active on auth endpoints (10/min)
- [ ] Google OAuth flow redirects and handles callback
- [ ] All DTOs validate input (invalid email → 400)
- [ ] Passwords stored as bcrypt hashes (never plaintext)

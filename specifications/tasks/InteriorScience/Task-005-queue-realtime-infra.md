# Task-005 — Queue & Real-Time Infrastructure

## Status: Not Started
## Depends On: Task-001, Task-002
## Blocked By: Task-001, Task-002

### 1. Objective
- **What:** Set up BullMQ job queue system with Redis, WebSocket gateway for real-time updates, job status tracking, and priority queue support.
- **Before:** Redis running in Docker but unused. No async job processing capability.
- **After:** BullMQ queues defined (segmentation, visualization). WebSocket gateway operational. API can dispatch AI jobs and clients receive real-time status updates (queued → processing → completed/failed). Priority queue support (paid > free).

### 2. Design Constraints
- **DC-1:** All AI processing must be asynchronous via BullMQ. API must never perform synchronous AI inference. Job status queryable via WebSocket or polling.
- **DC-4:** AI job queue must implement priority levels (paid > free) and per-user rate limiting. Queue depth monitoring with configurable circuit breaker threshold.
- **DC-6:** Application must function when AI worker is offline. AI availability is not a hard dependency.
- **TRD:** Free tier: 10 generations/day. Queue depth alert at >100.

### 3. Detailed Design

**NestJS Module:** `apps/api/src/modules/queue/`

**Files:**
- `queue.module.ts` — Module with BullMQ registration for segmentation + visualization queues
- `queue.service.ts` — Job dispatch, status query, queue health, rate limiting
- `queue.processor.ts` — Base processor (placeholder — actual processing in Tasks 009/010)
- `queue.types.ts` — Job data interfaces (SegmentationJobData, VisualizationJobData)
- `queue.constants.ts` — Queue names, priority levels, rate limits

**WebSocket Module:** `apps/api/src/modules/websocket/`

**Files:**
- `websocket.gateway.ts` — NestJS WebSocket gateway (Socket.IO)
- `websocket.module.ts` — Module declaration
- `websocket.service.ts` — Methods to emit events to specific users/rooms

**Queue Architecture:**
- Queue: `segmentation` — SAM room segmentation jobs
- Queue: `visualization` — SD + ControlNet image generation jobs
- Priority levels: 1 (high/paid) to 5 (low/free)
- Job data includes: userId, roomPhotoId/designId, parameters, priority
- Job lifecycle events: waiting → active → completed/failed
- BullMQ event listeners forward status to WebSocket gateway

**WebSocket Events (server → client):**
- `job:status` — { jobId, status, progress?, queuePosition?, estimatedTime? }
- `job:completed` — { jobId, result: { imageUrl, thumbnailUrl } }
- `job:failed` — { jobId, error }
- `project:locked` — { projectId, lockedBy }
- `project:unlocked` — { projectId }
- `notification:new` — { notificationId, type, title, body }

**Notification Creation (within QueueService):**
- On BullMQ `completed` event: create Notification record for job creator (type: "visualization_completed", title: "Your visualization is ready")
- On BullMQ `failed` event (after all retries): create Notification record (type: "visualization_failed", title: "Visualization failed — tap to retry")
- Other modules (Task-007, Task-008) call NotificationService.create() for: project_shared, comment_added, member_invited

**WebSocket Events (client → server):**
- `subscribe:job` — { jobId }
- `subscribe:project` — { projectId }

**Circuit Breaker:**
- Monitor queue depth every 30 seconds
- If depth > 100 (configurable): reject new free-tier jobs with "high demand" message
- Paid-tier jobs always accepted
- Expose queue health endpoint: GET /api/queue/health

### 4. File Manifest & Impact Analysis

| Action | File Path | What Changes | Risk Level |
|--------|-----------|-------------|------------|
| CREATE | apps/api/src/modules/queue/queue.module.ts | Queue module with BullMQ config | Med |
| CREATE | apps/api/src/modules/queue/queue.service.ts | Job dispatch and management | Med |
| CREATE | apps/api/src/modules/queue/queue.processor.ts | Base processor placeholder | Low |
| CREATE | apps/api/src/modules/queue/queue.types.ts | Job data interfaces | Low |
| CREATE | apps/api/src/modules/queue/queue.constants.ts | Queue names, priorities | Low |
| CREATE | apps/api/src/modules/websocket/websocket.gateway.ts | WebSocket gateway | Med |
| CREATE | apps/api/src/modules/websocket/websocket.module.ts | WebSocket module | Low |
| CREATE | apps/api/src/modules/websocket/websocket.service.ts | Event emission methods | Low |
| MODIFY | apps/api/src/app.module.ts | Import QueueModule, WebSocketModule | Low |
| MODIFY | apps/api/package.json | Add @nestjs/bullmq, bullmq, @nestjs/websockets, @nestjs/platform-socket.io, socket.io | Low |

### 5. Dependency & Reference Check
- [ ] @nestjs/bullmq and bullmq installed
- [ ] @nestjs/websockets and @nestjs/platform-socket.io installed
- [ ] socket.io installed
- [ ] Redis connection configured (REDIS_URL in .env)
- [ ] AIJob Prisma model available for job status persistence (Task-002)
- [ ] Nginx configured for WebSocket upgrade (docker-compose)

### 6. Implementation Plan

**Step 1:** Install BullMQ and WebSocket dependencies.

**Step 2:** Create queue constants and types. Define queue names, priority levels, job data interfaces.

**Step 3:** Create queue module with BullMQ.forRoot (Redis connection) and BullMQ.registerQueue for segmentation and visualization queues.

**Step 4:** Create queue service. Methods: dispatchSegmentation(data, priority), dispatchVisualization(data, priority), getJobStatus(jobId), getQueueHealth(), checkRateLimit(userId). Rate limit check queries AIJob table for user's daily count.

**Step 5:** Create WebSocket gateway with authentication (verify JWT on connection). Implement subscribe/unsubscribe for job and project channels. Forward BullMQ job events to subscribed clients.

**Step 6:** Create WebSocket service for programmatic event emission from other modules.

**Step 7:** Create base queue processor (placeholder that logs job data — actual AI logic in Tasks 009/010).

**Step 8:** Register modules in AppModule. Update docker-compose Nginx config for WebSocket upgrade.

### 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|-----------|
| WebSocket connection drops on mobile (network switch) | Med | Socket.IO auto-reconnect with exponential backoff. Client re-subscribes to active jobs on reconnect. |
| Redis memory grows with stale jobs | Low | Configure BullMQ job retention: completed jobs removed after 24h, failed jobs retained 7 days. |
| Circuit breaker incorrectly blocks jobs | Low | Make threshold configurable via env var. Log all circuit breaker activations. Manual override endpoint for admins. |

### 8. Testing Strategy
- **Unit:** Queue service dispatches job with correct priority
- **Unit:** Rate limiter blocks after 10 free-tier generations/day
- **Unit:** Circuit breaker activates at threshold
- **Integration:** Dispatch job → receive job:status via WebSocket
- **Integration:** Job completion → receive job:completed via WebSocket
- **Integration:** Queue health endpoint returns accurate metrics
- **Edge:** AI worker offline → jobs stay queued, no crash
- **Edge:** WebSocket reconnection → re-subscribes to active jobs

### 9. Verification Criteria
- [ ] BullMQ queues (segmentation, visualization) registered and functional
- [ ] Jobs dispatched with correct priority levels
- [ ] WebSocket gateway accepts authenticated connections
- [ ] Job status updates received via WebSocket in real-time
- [ ] Rate limiting: 10 free-tier generations/day enforced
- [ ] Circuit breaker activates at queue depth >100
- [ ] Queue health endpoint (GET /api/queue/health) returns metrics
- [ ] Jobs persist when AI worker is offline (DC-6)
- [ ] Redis connection resilient to brief disconnects

# Project 1: TaskForge — Production-Ready Project & Task Management API

## 1. Project Idea & Real-World Use Case

**TaskForge** is a multi-tenant project/task management backend — think a slimmed-down Jira/Asana/Linear API. It's the ideal "one project, many concepts" vehicle because it naturally *requires* every backend concept you need to master:

- Multiple users with different roles → RBAC
- Teams owning projects, projects owning tasks, tasks having comments/attachments → relational modeling
- "Notify assignee when a task is due" → background jobs / task queues
- "Show me my 500 tasks, filtered, sorted, paginated" → query performance, caching
- "Don't let one user hammer the API" → rate limiting
- Real product you can demo in an interview and say "I built the auth, the caching layer, the migrations, the tests — all of it."

**Real-world analogue:** Linear, Jira, Asana, ClickUp (backend only, no frontend needed — Swagger UI is your frontend during development).

---

## 2. Complete Feature List

**Core domain**
- Users, Organizations (tenants), Teams, Projects, Tasks, Comments, Attachments, Notifications, Audit Logs

**Auth & Security**
- Registration, login, refresh tokens (JWT via OAuth2 Password flow)
- Password hashing (bcrypt/argon2), password reset flow
- Role-Based Access Control (Owner / Admin / Manager / Member / Viewer)
- Resource-level permission checks (can this user edit *this* task?)
- Rate limiting per user/IP
- Security headers, CORS, input sanitization

**Data & Querying**
- Full SQLAlchemy 2.0 async ORM, Alembic migrations
- Pagination (limit/offset **and** cursor-based)
- Filtering (status, assignee, due date range, priority)
- Sorting (multi-field)
- Search (basic ILIKE search → later Postgres full-text search)
- Soft deletes, optimistic locking (version column)

**Platform concerns**
- Dependency injection everywhere (DB session, current user, settings, services)
- Custom middleware (request timing, request ID, logging context)
- Global exception handlers (domain exceptions → clean HTTP responses)
- Lifespan events (DB pool warmup, Redis connection, cache prefill)
- Background tasks (`BackgroundTasks` for lightweight jobs)
- Redis caching (cache-aside pattern, cache invalidation on writes)
- Celery + Redis/RabbitMQ for heavy/async jobs (email notifications, digest reports)
- Structured logging (JSON logs, correlation IDs)
- Configuration management (pydantic-settings, `.env`, per-environment config)
- API versioning (`/api/v1`, `/api/v2` demo)
- OpenAPI customization (tags, descriptions, examples, custom docs branding)
- Testing (Pytest, httpx AsyncClient, test DB, fixtures, factories, coverage)
- Dockerized app + Postgres + Redis via Docker Compose
- CI pipeline (GitHub Actions: lint, test, build)

---

## 3. Folder Structure

```
taskforge/
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── main.py                     # app factory, lifespan, routers mounted
│   ├── core/
│   │   ├── config.py                # pydantic-settings
│   │   ├── security.py              # JWT, password hashing
│   │   ├── logging.py                # structured logging setup
│   │   ├── exceptions.py             # domain exceptions + handlers
│   │   ├── middleware.py             # request-id, timing, logging middleware
│   │   └── cache.py                  # redis client + cache decorators
│   ├── api/
│   │   ├── deps.py                   # shared dependencies (get_db, get_current_user, RBAC)
│   │   └── v1/
│   │       ├── router.py
│   │       ├── auth.py
│   │       ├── users.py
│   │       ├── organizations.py
│   │       ├── projects.py
│   │       ├── tasks.py
│   │       ├── comments.py
│   │       └── notifications.py
│   ├── models/                       # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── organization.py
│   │   ├── project.py
│   │   ├── task.py
│   │   └── audit_log.py
│   ├── schemas/                      # Pydantic request/response models
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── task.py
│   │   └── common.py                 # pagination, filters
│   ├── services/                     # business logic layer
│   │   ├── auth_service.py
│   │   ├── task_service.py
│   │   ├── notification_service.py
│   │   └── permission_service.py
│   ├── repositories/                 # DB access layer (repository pattern)
│   │   ├── base.py
│   │   ├── user_repo.py
│   │   └── task_repo.py
│   ├── workers/                      # Celery app + tasks
│   │   ├── celery_app.py
│   │   └── tasks.py
│   └── db/
│       ├── base.py
│       └── session.py
├── tests/
│   ├── conftest.py
│   ├── factories.py
│   ├── unit/
│   └── integration/
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── .github/workflows/ci.yml
├── alembic.ini
├── pyproject.toml
└── .env.example
```

---

## 4. Database Schema (core tables)

```
organizations
  id (PK), name, slug, created_at

users
  id (PK), email (unique), hashed_password, full_name,
  is_active, is_superuser, created_at

organization_members
  id (PK), organization_id (FK), user_id (FK),
  role (owner|admin|manager|member|viewer), joined_at

projects
  id (PK), organization_id (FK), name, description,
  status, created_by (FK users), created_at, is_deleted

tasks
  id (PK), project_id (FK), title, description,
  status (todo|in_progress|in_review|done),
  priority (low|medium|high|urgent),
  assignee_id (FK users, nullable), due_date,
  created_by (FK users), version (int, optimistic lock),
  created_at, updated_at, is_deleted

comments
  id (PK), task_id (FK), author_id (FK users),
  body, created_at

attachments
  id (PK), task_id (FK), file_url, file_name,
  uploaded_by (FK users), created_at

notifications
  id (PK), user_id (FK), type, payload (JSONB),
  is_read, created_at

audit_logs
  id (PK), actor_id (FK users), action, entity_type,
  entity_id, metadata (JSONB), created_at

refresh_tokens
  id (PK), user_id (FK), token_hash, expires_at, revoked
```

Relationships: Organization 1—N Members (M2M users↔orgs via role); Organization 1—N Projects; Project 1—N Tasks; Task 1—N Comments/Attachments; User 1—N Notifications/AuditLogs.

---

## 5–7. Milestone Roadmap (Tutorial topics → Advanced topics per milestone)

### Milestone 0 — Project Skeleton
- **Build:** FastAPI app factory, `/health` endpoint, project structure, `pyproject.toml`, git init.
- **Tutorial topics revised:** First Steps, Path Operations.
- **Advanced concepts introduced:** app-factory pattern, project layout conventions.

### Milestone 1 — Simple CRUD (no DB yet, in-memory)
- **Build:** `Task` model in-memory list; GET/POST/PUT/DELETE `/tasks`.
- **Tutorial topics:** Path Params, Query Params, Request Body, Pydantic models, Response Model, Status Codes, Path Operation Configuration.
- **Advanced concepts:** none yet — this is deliberate, pure tutorial reinforcement.

### Milestone 2 — Validation & Schema Design
- **Build:** Split schemas (Create/Update/Read), field validators, enums for status/priority, nested response models.
- **Tutorial topics:** Body - Fields, Body - Nested Models, Extra Data Types, Schema Extra Example, Response Model - Return Type.
- **Advanced concepts:** `model_validator`, custom validators, separating write vs. read schemas (a very common interview topic — "why not use one schema everywhere?").

### Milestone 3 — Real Database (SQLAlchemy 2.0 + Alembic)
- **Build:** Postgres via Docker, async SQLAlchemy 2.0 engine, `get_db` dependency, first Alembic migration, convert Task CRUD to use DB.
- **Tutorial topics:** SQL (Relational) Databases tutorial section, Dependencies (Classes as Dependencies).
- **Advanced concepts:** async SQLAlchemy 2.0 (`AsyncSession`, `select()` style), Alembic autogenerate & manual migrations, repository pattern (separating DB access from routes).
- **Interview angle:** "declarative vs imperative queries," "why async DB driver (asyncpg) instead of psycopg2 sync."

### Milestone 4 — Relationships, Filtering, Sorting, Pagination, Search
- **Build:** Add Project/Organization models with relationships; `/tasks?status=&priority=&assignee_id=&sort=&page=&page_size=&search=`.
- **Tutorial topics:** Query Parameters and String Validations, Query Parameter Models.
- **Advanced concepts:** SQL joins via ORM relationships, N+1 query problem & `selectinload`/`joinedload`, offset vs. cursor pagination, dynamic filter-building patterns, `ILIKE`/full-text search basics.
- **Interview angle:** classic "how do you paginate a large dataset efficiently" question.

### Milestone 5 — Authentication (OAuth2 + JWT)
- **Build:** `/auth/register`, `/auth/login` (OAuth2PasswordRequestForm), JWT access + refresh tokens, `get_current_user` dependency.
- **Tutorial topics:** Security section in full (OAuth2, JWT, Get Current User, Password Hashing).
- **Advanced concepts:** access vs refresh token strategy, token revocation table, secure password hashing (argon2 vs bcrypt trade-offs), storing hashed refresh tokens.
- **Interview angle:** "how do you invalidate a JWT," "access vs refresh token," "where do you store tokens client-side."

### Milestone 6 — Authorization (RBAC + Resource-Level Permissions)
- **Build:** Role enum on `organization_members`, `require_role()` dependency factory, resource-ownership checks (e.g., only assignee/manager can update a task).
- **Tutorial topics:** Dependencies with yield, Sub-dependencies, Dependencies in path operation decorators.
- **Advanced concepts:** RBAC vs ABAC, dependency-factory pattern for parametrized permission checks, permission service layer.
- **Interview angle:** "RBAC vs ABAC," "how to design a permission system that scales to more roles."

### Milestone 7 — Middleware, Exception Handling, Logging, Config
- **Build:** Request-ID middleware, timing middleware, global exception handlers for custom domain exceptions (`TaskNotFoundError`, `PermissionDeniedError`), structured JSON logging, `pydantic-settings` for env-based config.
- **Tutorial topics:** Middleware, Handling Errors, Custom Response, CORS.
- **Advanced concepts:** exception hierarchy design, correlation-ID propagation into logs, 12-factor config, environment-specific settings (dev/staging/prod).
- **Interview angle:** "how do you make errors consistent across a large API," "how do you trace a request across logs."

### Milestone 8 — Lifespan Events, Background Tasks, Redis Caching
- **Build:** `lifespan` context manager (DB pool + Redis connection setup/teardown), `BackgroundTasks` for "send welcome email" style light jobs, Redis cache-aside for `GET /projects/{id}` and task lists, cache invalidation on writes.
- **Tutorial topics:** Events (startup/shutdown → lifespan), Background Tasks.
- **Advanced concepts:** cache-aside pattern, cache stampede awareness, TTL strategy, when `BackgroundTasks` is *not* enough (segue into Celery).
- **Interview angle:** "cache invalidation strategies," "BackgroundTasks vs Celery — when do you pick which."

### Milestone 9 — Task Queues: Celery + Redis/RabbitMQ
- **Build:** Celery worker for "send digest email," "generate weekly report," wired to Redis (or RabbitMQ) as broker; `/reports/generate` returns a task ID, `/reports/status/{id}` polls result.
- **Tutorial topics:** (none new from core tutorial — this extends Background Tasks conceptually).
- **Advanced concepts:** broker vs backend, Celery vs BackgroundTasks vs Kafka decision matrix (see section below), task retries/idempotency, dead-letter handling basics.
- **Interview angle:** "when would you use Kafka vs RabbitMQ vs Celery," "how do you guarantee a task runs exactly/at-least once."

### Milestone 10 — Rate Limiting & API Versioning
- **Build:** Redis-backed rate limiter (sliding window) as middleware/dependency; introduce `/api/v2/tasks` with a breaking change (e.g., new pagination shape) alongside v1.
- **Tutorial topics:** Path Operation Advanced Configuration.
- **Advanced concepts:** token-bucket vs sliding-window rate limiting, URI vs header-based versioning trade-offs, deprecation strategy.
- **Interview angle:** "how do you version a public API without breaking existing clients."

### Milestone 11 — OpenAPI Customization & Documentation
- **Build:** Custom `openapi_tags`, per-route `summary`/`description`/`responses`, custom Swagger UI branding, `response_model_exclude_none`, examples in schemas.
- **Tutorial topics:** Metadata and Docs URLs, Path Operation Advanced Configuration, Extending OpenAPI.
- **Advanced concepts:** generating client SDKs from OpenAPI spec, contract-first thinking.

### Milestone 12 — Testing (Pytest)
- **Build:** `conftest.py` with test DB (separate schema or SQLite/Postgres via testcontainers), `httpx.AsyncClient`, factories (factory_boy) for test data, unit tests for services, integration tests for endpoints, auth fixtures, coverage report.
- **Tutorial topics:** Testing.
- **Advanced concepts:** test pyramid (unit vs integration vs e2e), dependency overrides for testing, testcontainers vs mocked DB trade-off, mocking Redis/Celery in tests.
- **Interview angle:** "how do you test an endpoint that depends on the DB and auth," "how do you keep tests fast."

### Milestone 13 — Docker, Docker Compose, CI/CD
- **Build:** Multi-stage Dockerfile, `docker-compose.yml` (app, Postgres, Redis, Celery worker, optional RabbitMQ), GitHub Actions pipeline (lint → test → build image).
- **Tutorial topics:** (Deployment section of docs, conceptually).
- **Advanced concepts:** multi-stage builds, health checks, `depends_on` with condition, secrets via env files, CI caching of dependencies.
- **Interview angle:** "how do you containerize a FastAPI app for production," "blue-green vs rolling deploys" (conceptual).

### Milestone 14 — Security Hardening & Production Readiness
- **Build:** Security headers middleware, strict CORS config, input sanitization audit, dependency vulnerability scan, secrets management review, audit log write-through on sensitive actions.
- **Advanced concepts:** OWASP API Top 10 walkthrough against your own API, secure defaults checklist.
- **Interview angle:** "what are the OWASP API security top risks and how did you mitigate them in this project."

---

## Where Celery / RabbitMQ / Kafka / Task Queues Fit

| Tool | Role in TaskForge | When to reach for it |
|---|---|---|
| **BackgroundTasks (FastAPI built-in)** | Fire-and-forget, sub-second jobs tied to the request lifecycle (e.g., log an audit entry) | Lightweight jobs that don't need retries, monitoring, or to survive a process restart |
| **Celery + Redis (broker+backend)** | Digest emails, report generation, scheduled reminders | You need retries, scheduling (Celery beat), task result tracking, and a worker pool separate from your API process |
| **Celery + RabbitMQ (broker)** | Swap-in for Redis broker when you need stronger delivery guarantees (ack/nack, DLQ) | Higher-reliability job queues, complex routing (fanout/topic exchanges) |
| **Kafka** | Not a task queue — a distributed event log. In TaskForge, would carry domain events (`task.created`, `task.completed`) for downstream consumers (analytics service, search indexer) | You have *multiple independent consumers* of the same event stream, need replay, or are building an event-driven microservice architecture — overkill for a single-service app, valuable to *understand* for interviews |

Interview framing to practice: *"Celery answers 'how do I run this job asynchronously and reliably,' Kafka answers 'how do multiple services agree on what happened.'"*

---

## 8. Stretch Goals for Production Readiness

- Multi-tenancy with row-level security or schema-per-tenant
- Postgres full-text search (`tsvector`) or OpenSearch integration
- WebSocket endpoint for live task-board updates
- Feature flags (e.g., via a simple `feature_flags` table or LaunchDarkly-style service)
- Observability: Prometheus metrics endpoint + Grafana dashboard, OpenTelemetry tracing
- Blue-green or canary deployment notes (even if only documented, not implemented)
- API gateway / reverse proxy (Nginx/Traefik) in front of the compose stack
- Horizontal scaling: multiple Uvicorn/Gunicorn workers behind a load balancer
- Database read replicas for read-heavy endpoints
- Secrets manager integration (Vault/AWS Secrets Manager) instead of `.env` in prod

---

## 9. Common Interview Questions (sampled per milestone)

- Why use `async def` vs `def` for a route — when does async actually help?
- Explain dependency injection in FastAPI and why it's better than importing a global DB session.
- Difference between `response_model` and returning the ORM object directly — why not couple them?
- How do you prevent the N+1 query problem with SQLAlchemy relationships?
- Access token vs refresh token — why two tokens instead of one long-lived token?
- How would you implement RBAC that scales beyond 5 roles?
- Cache invalidation is one of the two hard problems in CS — how do you handle it here?
- BackgroundTasks vs Celery vs Kafka — draw the decision boundary.
- How do you version an API without breaking existing consumers?
- How do you write a test for an endpoint that requires authentication and touches the DB?
- What's your strategy for zero-downtime deployment of a FastAPI service?
- Walk me through what happens, step by step, from an HTTP request hitting Uvicorn to a JSON response leaving your app.

---

## 10. Recommended Libraries & Rationale

| Library | Why |
|---|---|
| `fastapi`, `uvicorn[standard]` | The framework + ASGI server |
| `sqlalchemy>=2.0` (async) + `asyncpg` | Modern typed ORM with native async support |
| `alembic` | Industry-standard migrations, pairs natively with SQLAlchemy |
| `pydantic-settings` | Typed, validated config from env vars — replaces manual `os.environ` |
| `python-jose` or `pyjwt` | JWT encode/decode |
| `passlib[argon2]` or `argon2-cffi` | Secure password hashing |
| `redis` (async client) | Caching + Celery broker/backend + rate limiting |
| `celery` | Mature, well-documented task queue with retries/scheduling |
| `httpx` | Async test client (also great for calling other services) |
| `pytest`, `pytest-asyncio`, `factory_boy` | Test framework, async test support, test data factories |
| `structlog` or stdlib `logging` + JSON formatter | Structured, greppable logs |
| `slowapi` (or custom Redis-based limiter) | Simple rate limiting for FastAPI |
| `ruff` + `mypy` | Fast linting + static typing discipline |
| Docker, Docker Compose | Reproducible local + prod-like environment |

---

## 11. Suggested Git Commit Sequence

```
M0:  chore: scaffold FastAPI app with health check
M1:  feat: in-memory task CRUD (tutorial CRUD basics)
M2:  refactor: split Create/Update/Read schemas + validators
M3:  feat: add Postgres + async SQLAlchemy + Alembic, migrate Task CRUD to DB
M4:  feat: add Project/Organization models, filtering/sorting/pagination/search
M5:  feat: add OAuth2 password flow + JWT auth (access + refresh tokens)
M6:  feat: add RBAC + resource-level permission checks
M7:  feat: add middleware, custom exceptions, structured logging, settings mgmt
M8:  feat: add lifespan events, BackgroundTasks, Redis caching layer
M9:  feat: integrate Celery + Redis for async report/notification jobs
M10: feat: add rate limiting + API v2 with versioning strategy
M11: docs: customize OpenAPI metadata, tags, examples
M12: test: add pytest suite (unit + integration) with fixtures/factories
M13: chore: Dockerize app + docker-compose (app, db, redis, worker) + CI pipeline
M14: security: hardening pass — headers, CORS, audit logging, OWASP checklist
```

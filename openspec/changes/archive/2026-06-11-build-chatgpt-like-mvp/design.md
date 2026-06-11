## Context

The repository is currently empty except for Git and OpenSpec scaffolding. The MVP is a real API-backed web chat product for external users, with a ChatGPT-like experience, email/password authentication, persisted chat history, OpenAI and DeepSeek support, and a backend provider abstraction that keeps provider-specific API differences out of the React frontend.

The first version optimizes for a usable product foundation rather than a complete multi-model platform. Billing, teams, user-managed API keys, OAuth, model comparison, file upload, and rich admin controls are intentionally deferred.

## Goals / Non-Goals

**Goals:**

- Deliver a React + FastAPI chat product with real streaming LLM responses.
- Protect real API usage with authentication, server-side provider keys, input limits, timeout handling, and a simple daily per-user message limit.
- Persist users, sessions, conversations, messages, model defaults, and provider/model metadata.
- Keep the frontend provider-agnostic by exposing unified backend APIs and stream events.
- Build the data model with SQLite for MVP development while keeping SQLAlchemy/Alembic migrations portable to Postgres later.
- Follow the broad ChatGPT interaction pattern: sidebar history, main thread, model selector, composer, account menu, markdown/code rendering, and clean loading/error states.

**Non-Goals:**

- Pixel-perfect cloning of ChatGPT.
- Billing, plans, usage purchase, or payment flows.
- Teams, organizations, role-based access control, or shared workspaces.
- User-managed provider API keys.
- OAuth, email verification, password reset, two-factor auth, or profile settings.
- Multi-model comparison, simultaneous provider calls, model recommendations, or price/quality rankings.
- File upload, image generation, voice, memory, custom agents, custom GPTs, or tool calling.
- Full-text conversation search or public sharing links.

## Decisions

### React + FastAPI Split

Use a React + TypeScript frontend, likely Vite-based, and a FastAPI backend. This makes the UI and API boundaries explicit, keeps provider credentials on the server, and leaves room for the backend to grow into a broader multi-provider or workflow runtime later.

Alternative considered: Next.js full stack. Next.js would reduce initial project count and make simple auth convenient, but React + FastAPI better matches the desired separation and future backend expansion.

### Tailwind CSS for ChatGPT-like UI

Use Tailwind CSS for the MVP UI. The product needs a dense, responsive application shell with repeated layout refinements; Tailwind supports fast iteration without adding a heavier component framework.

Alternative considered: plain CSS modules. CSS modules are simple, but they would slow down early layout exploration and repeated utility-level adjustments.

### SQLite + SQLAlchemy + Alembic

Use SQLite for the MVP database with SQLAlchemy models and Alembic migrations. This keeps local setup light while preserving a path to Postgres once the product needs production-grade concurrency, managed backups, or larger user volume.

Alternative considered: Postgres from day one. Postgres is the likely production target, but it adds setup overhead before the MVP validates core flows.

### httpOnly Cookie Sessions

Use server-side sessions stored in the database and referenced by an httpOnly cookie. The browser app does not need direct token access, and the backend can revoke or expire sessions during logout or cleanup.

Alternative considered: JWT stored in localStorage. That is common for API/mobile scenarios but exposes bearer tokens to frontend JavaScript and makes revocation less direct.

### Provider Adapter Boundary

Route chat requests through a backend provider router with OpenAI and DeepSeek adapters. Each adapter converts the product's internal chat request into the provider-specific API call and returns unified stream chunks to the backend API.

Conversation records store a default provider/model. Assistant messages also store the actual provider/model used so users can switch models mid-conversation while preserving accurate history.

### SSE Streaming

Use Server-Sent Events for streaming assistant responses from FastAPI to React. Chat responses are one-way streams from server to browser, so SSE is simpler than WebSockets and easier to test.

Alternative considered: WebSockets. WebSockets are useful for bidirectional collaboration or realtime presence, neither of which is in scope.

### Minimal Usage Guardrails

Enforce authentication for chat, server-side provider keys only, a daily per-user message limit of 50, a single-message input limit of 8000 characters, and a 60-second provider timeout. These limits are intentionally simple and can become configurable later.

## Risks / Trade-offs

- Real API cost can grow unexpectedly -> Enforce auth, daily message limits, input limits, and timeouts before any provider call.
- Provider streaming formats differ -> Keep provider-specific parsing inside adapters and expose a stable internal stream event shape.
- SQLite may not suit production concurrency -> Use SQLAlchemy/Alembic and avoid SQLite-specific assumptions where practical.
- Cookie sessions require CSRF awareness -> Use SameSite cookie settings, JSON API conventions, and origin checks for state-changing endpoints where needed.
- ChatGPT-like styling can sprawl -> Keep UI components organized around application shell, sidebar, thread, composer, auth screens, and shared controls.
- First-message titles can be low quality -> Accept this for MVP and keep title generation isolated so a model-generated title job can be added later.

## Migration Plan

1. Initialize the React frontend, FastAPI backend, shared development scripts, and environment templates.
2. Add database migrations for users, sessions, conversations, messages, and usage counters.
3. Build auth APIs and frontend login/register/logout flows.
4. Build conversation CRUD and sidebar history.
5. Build provider adapters and the streaming chat endpoint.
6. Build the ChatGPT-like chat UI and connect it to SSE streaming.
7. Add guardrails, tests, and basic developer documentation.

Rollback for the MVP is straightforward before production launch: disable provider API keys, stop the backend service, and retain the SQLite database for inspection.

## Open Questions

- Which exact OpenAI and DeepSeek model IDs should be the default configured values?
- Should deleted conversations be soft-deleted for recovery/audit, or hard-deleted for simplicity? The MVP assumes soft delete unless implementation constraints argue otherwise.
- Should the first public deployment use SQLite or move to Postgres before inviting users beyond a small beta?

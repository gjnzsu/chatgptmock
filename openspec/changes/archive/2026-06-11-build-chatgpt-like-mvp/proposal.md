## Why

Users need a web chat product that feels familiar like ChatGPT while allowing them to choose between multiple real LLM providers. Building the MVP now establishes the core authenticated chat, history, and provider-routing foundation without overcommitting to billing, teams, or advanced multi-model comparison features.

## What Changes

- Add an authenticated React + FastAPI web application for real API-backed chat.
- Add email/password registration, login, logout, and httpOnly cookie sessions.
- Add ChatGPT-like chat UX with a left conversation sidebar, main message thread, centered composer, model picker, account menu, streaming replies, stop generation, markdown rendering, and error states.
- Add persisted conversation history with new chat, open existing chat, delete conversation, and first-user-message-derived titles.
- Add a lightweight backend provider abstraction with OpenAI and DeepSeek adapters.
- Add hybrid model behavior where each conversation has a default provider/model and each assistant message records the actual provider/model used.
- Add server-side provider API key configuration through environment variables.
- Add minimal usage and safety guardrails for real API calls, including authenticated chat access, per-user daily message limits, input length limits, provider timeout, and clean provider error handling.
- Do not add billing, teams, OAuth, password reset, email verification, user-managed API keys, multi-model comparison, file upload, image, voice, memory, sharing, or admin tools in this MVP.

## Capabilities

### New Capabilities

- `user-auth`: Email/password user registration, login, logout, and httpOnly cookie session handling.
- `chat-conversations`: Creation, persistence, listing, opening, deletion, and title generation for chat conversations and messages.
- `model-provider-routing`: Backend routing of chat requests through OpenAI and DeepSeek provider adapters with recorded provider/model metadata.
- `chat-streaming-ui`: ChatGPT-like React chat interface with model selection, streaming responses, stop generation, markdown/code rendering, and error/loading states.
- `usage-guardrails`: Minimal limits and safeguards for real LLM API usage.

### Modified Capabilities

No existing capabilities are modified.

## Impact

- Adds a React + TypeScript frontend, likely Vite-based, styled with Tailwind CSS.
- Adds a FastAPI backend with SQLAlchemy/Alembic persistence.
- Adds SQLite as the MVP database, with schema choices intended to remain portable to Postgres later.
- Adds environment configuration for OpenAI and DeepSeek API keys and default model names.
- Adds API endpoints for auth, session state, conversations, messages, model listing, and streaming chat.
- Adds frontend state and API clients for auth, history, model selection, and SSE chat streaming.
- Adds tests for authentication, provider routing, conversation persistence, guardrails, and key UI flows.

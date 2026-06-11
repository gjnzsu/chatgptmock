## 1. Project Foundation

- [x] 1.1 Create frontend and backend project structure for React + TypeScript + Vite and FastAPI.
- [x] 1.2 Add development scripts for running frontend, backend, formatting, linting, and tests.
- [x] 1.3 Add Tailwind CSS frontend styling setup and baseline application shell styles.
- [x] 1.4 Add backend configuration loading for database URL, session settings, provider API keys, default model IDs, usage limits, and provider timeout.
- [x] 1.5 Add environment example files and startup documentation.

## 2. Persistence Layer

- [x] 2.1 Add SQLAlchemy database setup and Alembic migration infrastructure.
- [x] 2.2 Create user, session, conversation, message, and usage counter models.
- [x] 2.3 Add initial migration for the MVP schema.
- [x] 2.4 Add repository/service helpers for user lookup, session lookup, conversation ownership checks, message persistence, and daily usage counting.
- [x] 2.5 Add backend tests covering schema creation and core persistence helpers.

## 3. Authentication

- [x] 3.1 Implement password hashing and verification utilities.
- [x] 3.2 Implement registration API with duplicate email handling and secure password storage.
- [x] 3.3 Implement login API that creates a server-side session and sets an httpOnly cookie.
- [x] 3.4 Implement session introspection and logout APIs.
- [x] 3.5 Add backend authentication dependency for protected APIs.
- [x] 3.6 Build React login, registration, logout, and authenticated route state.
- [x] 3.7 Add tests for registration, login, invalid credentials, session persistence, logout, and unauthenticated protected access.

## 4. Conversation History

- [x] 4.1 Implement conversation creation on first user message with title derived from the first message.
- [x] 4.2 Implement APIs to list, open, and delete authenticated user's conversations.
- [x] 4.3 Implement message persistence for user and assistant messages with timestamps and ownership checks.
- [x] 4.4 Build sidebar history UI with new chat, open conversation, and delete conversation actions.
- [x] 4.5 Add tests for conversation creation, history ordering, user isolation, opening conversations, deletion, and title derivation.

## 5. Provider Routing

- [x] 5.1 Define internal provider adapter interfaces and unified chat stream event types.
- [x] 5.2 Implement OpenAI adapter using server-side OpenAI configuration.
- [x] 5.3 Implement DeepSeek adapter using server-side DeepSeek configuration.
- [x] 5.4 Implement available models API that only returns configured providers/models.
- [x] 5.5 Persist conversation default provider/model and assistant message provider/model metadata.
- [x] 5.6 Normalize provider timeout, rate limit, authentication, and service errors into user-safe application errors.
- [x] 5.7 Add tests for provider selection, missing provider configuration, model metadata persistence, and error normalization.

## 6. Streaming Chat API

- [x] 6.1 Implement authenticated SSE chat endpoint that validates conversation ownership and selected model.
- [x] 6.2 Enforce 8000-character single-message input limit before calling providers.
- [x] 6.3 Enforce 50-message per-user daily provider-backed usage limit before calling providers.
- [x] 6.4 Enforce 60-second provider timeout and cancellation handling.
- [x] 6.5 Persist completed assistant responses and usage counter updates after successful generation.
- [x] 6.6 Handle stopped or failed streams without duplicating user messages.
- [x] 6.7 Add tests for streaming success, unauthenticated access, guardrail rejection, timeout, provider failure, and persistence after completion.

## 7. ChatGPT-like Frontend

- [x] 7.1 Build authenticated chat shell layout with sidebar, main thread, model selector, composer, and account menu.
- [x] 7.2 Implement model loading and selection using the backend available models API.
- [x] 7.3 Implement sending messages and consuming SSE chunks into an in-progress assistant response.
- [x] 7.4 Implement stop generation from the frontend using stream cancellation.
- [x] 7.5 Implement markdown and code block rendering for assistant messages.
- [x] 7.6 Implement loading, empty state, streaming state, stopped state, and provider error state UI.
- [x] 7.7 Add frontend tests for auth gating, history interactions, model selection, streaming rendering, stop generation, and error display.

## 8. Verification

- [x] 8.1 Run backend unit and API tests.
- [x] 8.2 Run frontend unit/component tests.
- [x] 8.3 Run linting and formatting checks for frontend and backend.
- [x] 8.4 Perform a local end-to-end smoke test with real or explicitly mocked provider credentials.
- [x] 8.5 Review OpenSpec requirements against implemented behavior and note any deferred work.

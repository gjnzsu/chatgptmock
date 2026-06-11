# model-provider-routing Specification

## Purpose
TBD - created by archiving change build-chatgpt-like-mvp. Update Purpose after archive.
## Requirements
### Requirement: Supported providers
The system SHALL support OpenAI and DeepSeek as real chat completion providers in the MVP.

#### Scenario: List available models
- **WHEN** an authenticated user opens the model selector
- **THEN** the system SHALL expose configured OpenAI and DeepSeek model options

### Requirement: Server-side provider credentials
The system MUST keep provider API keys on the backend and MUST NOT expose provider API keys to the frontend.

#### Scenario: Frontend sends chat request
- **WHEN** the frontend starts a chat request
- **THEN** the request SHALL include the selected provider and model but not any provider API key

### Requirement: Provider routing
The system SHALL route chat requests to the selected provider and model through backend provider adapters.

#### Scenario: OpenAI request
- **WHEN** an authenticated user sends a message with an OpenAI model selected
- **THEN** the backend SHALL call the OpenAI adapter with the conversation context

#### Scenario: DeepSeek request
- **WHEN** an authenticated user sends a message with a DeepSeek model selected
- **THEN** the backend SHALL call the DeepSeek adapter with the conversation context

### Requirement: Hybrid model metadata
The system SHALL store a default provider/model on each conversation and the actual provider/model used on each assistant message.

#### Scenario: Switch model mid-conversation
- **WHEN** a user changes the selected model during an existing conversation and sends another message
- **THEN** the system SHALL use the newly selected model for the next assistant response and record that provider/model on the assistant message

### Requirement: Provider error normalization
The system SHALL translate provider failures into consistent application errors.

#### Scenario: Provider unavailable
- **WHEN** a provider call fails due to timeout, authentication, rate limit, or provider service error
- **THEN** the system SHALL return a user-safe error state without leaking provider secrets


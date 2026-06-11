# usage-guardrails Specification

## Purpose
TBD - created by archiving change build-chatgpt-like-mvp. Update Purpose after archive.
## Requirements
### Requirement: Authenticated chat access
The system MUST require an authenticated session before any real provider chat request is made.

#### Scenario: Unauthenticated chat attempt
- **WHEN** a request without a valid session attempts to start chat generation
- **THEN** the system SHALL reject the request before calling any provider

### Requirement: Daily message limit
The system SHALL enforce a per-user daily message limit for provider-backed chat requests.

#### Scenario: User within limit
- **WHEN** an authenticated user has sent fewer than 50 provider-backed messages for the current day
- **THEN** the system SHALL allow the next valid chat request to proceed

#### Scenario: User exceeds limit
- **WHEN** an authenticated user has reached 50 provider-backed messages for the current day
- **THEN** the system SHALL reject additional provider-backed chat requests with a clear limit error

### Requirement: Input length limit
The system SHALL reject single user messages longer than 8000 characters.

#### Scenario: Oversized user message
- **WHEN** an authenticated user submits a message longer than 8000 characters
- **THEN** the system SHALL reject the message before calling any provider

### Requirement: Provider timeout
The system SHALL enforce a 60-second timeout for provider calls.

#### Scenario: Provider timeout reached
- **WHEN** a provider does not complete or continue streaming within the configured timeout window
- **THEN** the system SHALL cancel the provider request and return a user-safe timeout error

### Requirement: Configured provider availability
The system SHALL only expose providers and models that have the required server-side configuration.

#### Scenario: Missing provider API key
- **WHEN** a provider API key is not configured on the backend
- **THEN** the system SHALL not offer that provider as an available chat option


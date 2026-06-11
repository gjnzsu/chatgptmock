# chat-conversations Specification

## Purpose
TBD - created by archiving change build-chatgpt-like-mvp. Update Purpose after archive.
## Requirements
### Requirement: Conversation creation
The system SHALL create a conversation when an authenticated user starts a new chat and sends the first message.

#### Scenario: First message creates conversation
- **WHEN** an authenticated user sends a first message from an empty chat
- **THEN** the system SHALL create a conversation owned by that user and persist the user message

### Requirement: Conversation history list
The system SHALL show authenticated users their own conversation history ordered by most recently updated first.

#### Scenario: Load history
- **WHEN** an authenticated user opens the chat application
- **THEN** the system SHALL display that user's non-deleted conversations in the sidebar

#### Scenario: User isolation
- **WHEN** an authenticated user requests conversation history
- **THEN** the system SHALL exclude conversations owned by other users

### Requirement: Conversation opening
The system SHALL allow an authenticated user to open one of their previous conversations and view its messages.

#### Scenario: Open existing conversation
- **WHEN** an authenticated user selects a conversation from the sidebar
- **THEN** the system SHALL load the conversation messages in chronological order

### Requirement: Conversation titles
The system SHALL title a new conversation from the first user message using a truncated text value.

#### Scenario: Derive title
- **WHEN** the first user message is persisted for a new conversation
- **THEN** the system SHALL store a readable title derived from that message without making an additional model call

### Requirement: Conversation deletion
The system SHALL allow an authenticated user to delete one of their conversations from history.

#### Scenario: Delete conversation
- **WHEN** an authenticated user deletes a conversation they own
- **THEN** the system SHALL remove that conversation from the visible history list

#### Scenario: Delete another user's conversation
- **WHEN** an authenticated user attempts to delete a conversation they do not own
- **THEN** the system SHALL reject the request

### Requirement: Message persistence
The system SHALL persist user and assistant messages for each conversation.

#### Scenario: Persist assistant response
- **WHEN** an assistant response completes successfully
- **THEN** the system SHALL persist the assistant message with content, role, provider metadata, and timestamps


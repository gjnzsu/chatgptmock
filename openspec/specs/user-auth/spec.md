# user-auth Specification

## Purpose
TBD - created by archiving change build-chatgpt-like-mvp. Update Purpose after archive.
## Requirements
### Requirement: User registration
The system SHALL allow a new user to register with an email address and password.

#### Scenario: Successful registration
- **WHEN** an unauthenticated visitor submits a valid unused email address and valid password
- **THEN** the system SHALL create a user account with a hashed password and establish an authenticated session

#### Scenario: Duplicate email
- **WHEN** an unauthenticated visitor submits an email address already assigned to an existing user
- **THEN** the system SHALL reject registration with a clear duplicate-account error

### Requirement: User login
The system SHALL allow an existing user to log in with email and password.

#### Scenario: Successful login
- **WHEN** a registered user submits the correct email and password
- **THEN** the system SHALL establish an authenticated session using an httpOnly cookie

#### Scenario: Invalid credentials
- **WHEN** a visitor submits an unknown email or incorrect password
- **THEN** the system SHALL reject the login without revealing whether the email exists

### Requirement: Session persistence
The system SHALL persist browser login state through a server-side session referenced by an httpOnly cookie.

#### Scenario: Refresh authenticated app
- **WHEN** an authenticated user refreshes the browser
- **THEN** the system SHALL keep the user authenticated until the session expires or is revoked

#### Scenario: Unauthenticated API access
- **WHEN** a request without a valid session attempts to access authenticated chat or history APIs
- **THEN** the system SHALL reject the request with an authentication error

### Requirement: User logout
The system SHALL allow an authenticated user to log out.

#### Scenario: Successful logout
- **WHEN** an authenticated user chooses logout
- **THEN** the system SHALL revoke the active session and clear the session cookie

### Requirement: Password storage
The system MUST never store plaintext passwords.

#### Scenario: Password persisted
- **WHEN** a user registers or changes authentication credentials
- **THEN** the system SHALL store only a secure password hash


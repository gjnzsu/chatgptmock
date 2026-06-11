# ChatGPT Mock

ChatGPT Mock is a React + FastAPI MVP for a ChatGPT-like multi-provider chat product.

## Stack

- Frontend: React, TypeScript, Vite, Tailwind CSS
- Backend: FastAPI, SQLAlchemy, Alembic
- Database: SQLite by default
- Providers: OpenAI and DeepSeek through backend adapters
- Auth: email/password with httpOnly cookie sessions

## Setup

1. Install Python dependencies:

```powershell
python -m pip install -e .[dev]
```

2. Install Node dependencies:

```powershell
npm install
npm --prefix frontend install
```

3. Copy `.env.example` to `.env` and add provider keys.

For local UI/API testing without real provider calls, set:

```text
USE_MOCK_PROVIDERS=true
OPENAI_API_KEY=test
DEEPSEEK_API_KEY=test
```

## Run

```powershell
npm run dev
```

The backend runs on `http://localhost:8000` and the frontend runs on `http://localhost:5173`.

## Test

```powershell
npm run test
```

Backend only:

```powershell
npm run test:backend
```

Frontend only:

```powershell
npm run test:frontend
```

## Notes

- Provider API keys are read only by the backend and are never sent to the frontend.
- Conversations are soft-deleted from visible history.
- Conversation titles are derived from the first user message.
- The MVP enforces a 50-message daily limit per user and an 8000-character single-message limit.

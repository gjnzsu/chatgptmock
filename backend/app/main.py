import asyncio
from collections.abc import AsyncIterator

from fastapi import Cookie, Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .config import Settings
from .database import Base, make_session_factory, session_dependency
from .models import Message, User
from .providers import ProviderError, ProviderRouter
from .schemas import AuthPayload, ChatRequest, ConversationCreate, UserRead
from .services import (
    append_message,
    authenticate_user,
    conversation_to_detail,
    conversation_to_read,
    create_conversation_with_message,
    create_session,
    create_user,
    delete_conversation,
    ensure_usage_allowed,
    get_active_session,
    get_owned_conversation,
    increment_usage,
    list_conversations,
    revoke_session,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    session_factory = make_session_factory(settings.database_url)
    Base.metadata.create_all(session_factory.kw["bind"])
    get_db = session_dependency(session_factory)
    router = ProviderRouter(settings)
    app = FastAPI(title="ChatGPT Mock")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def current_user(
        session_id: str | None = Cookie(default=None, alias=settings.session_cookie_name),
        db: Session = Depends(get_db),
    ) -> User:
        token = get_active_session(db, session_id)
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
        return token.user

    def set_session_cookie(response: Response, session_id: str) -> None:
        response.set_cookie(
            settings.session_cookie_name,
            session_id,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=settings.session_max_age,
        )

    @app.post("/api/auth/register", status_code=201, response_model=UserRead)
    def register(payload: AuthPayload, response: Response, db: Session = Depends(get_db)):
        user = create_user(db, payload.email, payload.password)
        token = create_session(db, user, settings)
        set_session_cookie(response, token.id)
        return user

    @app.post("/api/auth/login", response_model=UserRead)
    def login(payload: AuthPayload, response: Response, db: Session = Depends(get_db)):
        user = authenticate_user(db, payload.email, payload.password)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        token = create_session(db, user, settings)
        set_session_cookie(response, token.id)
        return user

    @app.get("/api/auth/me", response_model=UserRead)
    def me(user: User = Depends(current_user)):
        return user

    @app.post("/api/auth/logout", status_code=204)
    def logout(
        response: Response,
        session_id: str | None = Cookie(default=None, alias=settings.session_cookie_name),
        db: Session = Depends(get_db),
    ):
        revoke_session(db, session_id)
        response.delete_cookie(settings.session_cookie_name)
        return Response(status_code=204)

    @app.get("/api/models")
    def models(user: User = Depends(current_user)):
        del user
        return {"models": [item.model_dump() for item in router.available_models()]}

    @app.post("/api/conversations", status_code=201)
    def create_conversation(
        payload: ConversationCreate,
        user: User = Depends(current_user),
        db: Session = Depends(get_db),
    ):
        conversation = create_conversation_with_message(
            db, user, payload.message, payload.provider, payload.model
        )
        return conversation_to_read(conversation)

    @app.get("/api/conversations")
    def conversations(user: User = Depends(current_user), db: Session = Depends(get_db)):
        return [conversation_to_read(item).model_dump() for item in list_conversations(db, user)]

    @app.get("/api/conversations/{conversation_id}")
    def conversation_detail(
        conversation_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)
    ):
        conversation = get_owned_conversation(db, user, conversation_id)
        return conversation_to_detail(conversation).model_dump()

    @app.delete("/api/conversations/{conversation_id}", status_code=204)
    def remove_conversation(
        conversation_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)
    ):
        delete_conversation(db, user, conversation_id)
        return Response(status_code=204)

    @app.post("/api/chat/stream")
    async def chat_stream(
        payload: ChatRequest, user: User = Depends(current_user), db: Session = Depends(get_db)
    ):
        if len(payload.message) > settings.input_char_limit:
            raise HTTPException(
                status_code=413,
                detail=f"Message exceeds {settings.input_char_limit} character limit",
            )
        ensure_usage_allowed(db, user, settings)
        try:
            router.validate_model(payload.provider, payload.model)
        except ProviderError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        if payload.conversation_id:
            conversation = get_owned_conversation(db, user, payload.conversation_id)
            append_message(db, conversation, "user", payload.message)
        else:
            conversation = create_conversation_with_message(
                db, user, payload.message, payload.provider, payload.model
            )

        context = [
            {"role": message.role, "content": message.content}
            for message in db.query(Message)
            .filter(Message.conversation_id == conversation.id)
            .order_by(Message.created_at)
            .all()
        ]
        adapter = router.adapter_for(payload.provider)

        async def events() -> AsyncIterator[str]:
            content_parts: list[str] = []
            try:
                async with asyncio.timeout(settings.provider_timeout_seconds):
                    async for chunk in adapter.stream(payload.model, context):
                        content_parts.append(chunk)
                        yield f"data: {chunk}\n\n"
                assistant = append_message(
                    db,
                    conversation,
                    "assistant",
                    "".join(content_parts),
                    provider=payload.provider,
                    model=payload.model,
                )
                increment_usage(db, user)
                yield f"event: done\ndata: {assistant.id}\n\n"
            except TimeoutError:
                yield "event: error\ndata: Provider timed out\n\n"
            except ProviderError:
                yield "event: error\ndata: Provider unavailable\n\n"

        return StreamingResponse(events(), media_type="text/event-stream")

    return app


app = create_app()

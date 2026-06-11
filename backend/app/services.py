from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from .config import Settings
from .models import Conversation, Message, SessionToken, UsageCounter, User, utcnow
from .schemas import ConversationDetail, ConversationRead, MessageRead
from .security import hash_password, verify_password


def normalize_email(email: str) -> str:
    return email.strip().lower()


def create_user(db: Session, email: str, password: str) -> User:
    normalized = normalize_email(email)
    existing = db.scalar(select(User).where(User.email == normalized))
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=normalized, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == normalize_email(email)))
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


def create_session(db: Session, user: User, settings: Settings) -> SessionToken:
    token = SessionToken.create(user_id=user.id, days=settings.session_days)
    db.add(token)
    db.commit()
    db.refresh(token)
    return token


def get_active_session(db: Session, session_id: str | None) -> SessionToken | None:
    if not session_id:
        return None
    token = db.get(SessionToken, session_id)
    if not token or token.revoked_at:
        return None
    now = utcnow().replace(tzinfo=None)
    expires_at = token.expires_at.replace(tzinfo=None)
    if expires_at <= now:
        return None
    return token


def revoke_session(db: Session, session_id: str | None) -> None:
    token = get_active_session(db, session_id)
    if token:
        token.revoked_at = utcnow()
        db.commit()


def title_from_message(message: str) -> str:
    one_line = " ".join(message.split())
    return one_line[:80] or "New chat"


def create_conversation_with_message(
    db: Session, user: User, message: str, provider: str, model: str
) -> Conversation:
    conversation = Conversation(
        user_id=user.id,
        title=title_from_message(message),
        default_provider=provider,
        default_model=model,
    )
    db.add(conversation)
    db.flush()
    db.add(Message(conversation_id=conversation.id, role="user", content=message))
    db.commit()
    db.refresh(conversation)
    return conversation


def list_conversations(db: Session, user: User) -> list[Conversation]:
    stmt: Select[tuple[Conversation]] = (
        select(Conversation)
        .where(Conversation.user_id == user.id, Conversation.is_deleted.is_(False))
        .order_by(Conversation.updated_at.desc())
    )
    return list(db.scalars(stmt))


def get_owned_conversation(db: Session, user: User, conversation_id: str) -> Conversation:
    conversation = db.get(Conversation, conversation_id)
    if not conversation or conversation.user_id != user.id or conversation.is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return conversation


def delete_conversation(db: Session, user: User, conversation_id: str) -> None:
    conversation = get_owned_conversation(db, user, conversation_id)
    conversation.is_deleted = True
    conversation.updated_at = utcnow()
    db.commit()


def append_message(
    db: Session,
    conversation: Conversation,
    role: str,
    content: str,
    provider: str | None = None,
    model: str | None = None,
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        role=role,
        content=content,
        provider=provider,
        model=model,
    )
    conversation.updated_at = utcnow()
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_or_create_usage(db: Session, user: User) -> UsageCounter:
    today = date.today()
    counter = db.scalar(
        select(UsageCounter).where(UsageCounter.user_id == user.id, UsageCounter.day == today)
    )
    if counter:
        return counter
    counter = UsageCounter(user_id=user.id, day=today, message_count=0)
    db.add(counter)
    db.commit()
    db.refresh(counter)
    return counter


def ensure_usage_allowed(db: Session, user: User, settings: Settings) -> None:
    counter = get_or_create_usage(db, user)
    if counter.message_count >= settings.daily_message_limit:
        raise HTTPException(status_code=429, detail="Daily message limit reached")


def increment_usage(db: Session, user: User) -> None:
    counter = get_or_create_usage(db, user)
    counter.message_count += 1
    db.commit()


def message_to_read(message: Message) -> MessageRead:
    return MessageRead(
        id=message.id,
        role=message.role,
        content=message.content,
        provider=message.provider,
        model=message.model,
        created_at=message.created_at.isoformat(),
    )


def conversation_to_read(conversation: Conversation) -> ConversationRead:
    return ConversationRead(
        id=conversation.id,
        title=conversation.title,
        default_provider=conversation.default_provider,
        default_model=conversation.default_model,
        updated_at=conversation.updated_at.isoformat(),
    )


def conversation_to_detail(conversation: Conversation) -> ConversationDetail:
    return ConversationDetail(
        **conversation_to_read(conversation).model_dump(),
        messages=[message_to_read(message) for message in conversation.messages],
    )

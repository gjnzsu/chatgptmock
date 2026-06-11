from pydantic import BaseModel, ConfigDict, Field


class AuthPayload(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=200)


class UserRead(BaseModel):
    id: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class ConversationCreate(BaseModel):
    message: str = Field(min_length=1)
    provider: str
    model: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    provider: str
    model: str
    conversation_id: str | None = None


class MessageRead(BaseModel):
    id: str
    role: str
    content: str
    provider: str | None
    model: str | None
    created_at: str


class ConversationRead(BaseModel):
    id: str
    title: str
    default_provider: str
    default_model: str
    updated_at: str


class ConversationDetail(ConversationRead):
    messages: list[MessageRead]


class ModelOption(BaseModel):
    provider: str
    model: str
    label: str

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    model: str | None = Field(None)
    session_id: str | None = Field(None, description="Omit to start a new session")
    stream: bool = Field(False, description="Stream the response token by token")
    provider: str = Field("ollama", description="LLM provider to use: 'ollama' or 'anthropic'")
    tools_enabled: bool = Field(False, description="Enable agentic tool use")
    rag_enabled: bool = Field(False, description="Inject retrieved context before answering")
    system_prompt: str | None = Field(None, description="System prompt to prepend (not persisted in session)")


class ChatResponse(BaseModel):
    response: str
    model: str
    session_id: str

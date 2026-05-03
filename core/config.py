from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    default_model: str = "llama3.2"
    app_env: str = "development"
    sessions_dir: str = "data/sessions"

    anthropic_api_key: str = ""
    anthropic_default_model: str = "claude-sonnet-4-6"
    anthropic_max_tokens: int = 1024

    openai_api_key: str = ""
    openai_default_model: str = "gpt-4o-mini"
    openai_max_tokens: int = 1024

    cors_origins: str = "*"  # comma-separated list of allowed origins, or "*"

    platform_api_key: str = ""
    tools_base_dir: str = "data"
    tools_command_allowlist: str = "ls,pwd,date,echo"

    embedding_model: str = "nomic-embed-text"
    rag_collection: str = "documents"
    rag_top_k: int = 3
    rag_chunk_size: int = 500
    rag_chunk_overlap: int = 50
    chroma_persist_dir: str = "data/chroma"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

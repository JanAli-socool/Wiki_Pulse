from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    stream_url: str = Field(
        default="https://stream.wikimedia.org/v2/stream/recentchange",
        description="Wikimedia SSE stream URL",
    )
    stream_user_agent: str = Field(
        default="WikiPulse/0.1 (take-home assessment)",
        description="User agent for stream connection",
    )
    stream_reconnect_base_delay: float = Field(
        default=1.0,
        description="Base delay for exponential backoff reconnection (seconds)",
    )
    stream_reconnect_max_delay: float = Field(
        default=60.0,
        description="Maximum reconnection delay (seconds)",
    )

    openai_api_key: str = Field(
        default="",
        description="OpenAI API key for LLM features",
    )
    openai_model: str = Field(
        default="gpt-4o-mini",
        description="OpenAI model to use",
    )
    openai_timeout: float = Field(
        default=10.0,
        description="OpenAI request timeout (seconds)",
    )
    openai_max_retries: int = Field(
        default=2,
        description="Maximum retries for OpenAI requests",
    )

    ws_host: str = Field(default="0.0.0.0", description="WebSocket server host")
    ws_port: int = Field(default=8000, description="WebSocket server port")
    ws_ping_interval: float = Field(default=20.0, description="WebSocket ping interval (seconds)")
    ws_ping_timeout: float = Field(default=10.0, description="WebSocket ping timeout (seconds)")

    stats_edits_per_minute_window: int = Field(
        default=60,
        description="Window size for edits per minute (seconds)",
    )
    stats_top_pages_window: int = Field(
        default=300,
        description="Window size for top pages (seconds)",
    )
    stats_max_history_minutes: int = Field(
        default=10,
        description="Maximum history to keep for edits per minute chart",
    )

    pulse_cache_ttl: int = Field(
        default=30,
        description="Cache TTL for pulse summary (seconds)",
    )
    vandalism_cache_ttl: int = Field(
        default=300,
        description="Cache TTL for vandalism verdicts (seconds)",
    )

    log_level: str = Field(default="INFO", description="Logging level")


settings = Settings()
import os
from config import Settings


def test_settings_defaults(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    settings = Settings()
    assert settings.stream_url == "https://stream.wikimedia.org/v2/stream/recentchange"
    assert settings.openai_model == "gpt-4o-mini"
    assert settings.ws_port == 8000


def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("STREAM_URL", "https://custom.stream")
    monkeypatch.setenv("WS_PORT", "9000")
    settings = Settings()
    assert settings.openai_api_key == "test-key"
    assert settings.stream_url == "https://custom.stream"
    assert settings.ws_port == 9000
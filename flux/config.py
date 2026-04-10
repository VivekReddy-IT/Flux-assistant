"""Configuration and environment-backed app settings."""

import os
from dotenv import load_dotenv

load_dotenv()


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


class Config:
    # Server identity
    SERVER_NAME: str = os.getenv("SERVER_NAME", "Flux Assistant")
    SERVER_INSTRUCTIONS: str = os.getenv(
        "SERVER_INSTRUCTIONS",
        (
            "You are Flux, a practical voice-first helper. "
            "Use tools when useful, stay concise, and prioritize accuracy."
        ),
    )
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Assistant persona
    ASSISTANT_PERSONA_NAME: str = os.getenv("ASSISTANT_PERSONA_NAME", "Flux")
    ASSISTANT_TONE: str = os.getenv("ASSISTANT_TONE", "female")
    ASSISTANT_GREETING: str = os.getenv(
        "ASSISTANT_GREETING",
        "Hi, I am Flux. What should we focus on first?",
    )

    # Provider settings
    STT_PROVIDER: str = os.getenv("STT_PROVIDER", "sarvam")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")
    TTS_PROVIDER: str = os.getenv("TTS_PROVIDER", "openai")

    GEMINI_LLM_MODEL: str = os.getenv("GEMINI_LLM_MODEL", "gemini-2.5-flash")
    OPENAI_LLM_MODEL: str = os.getenv("OPENAI_LLM_MODEL", "gpt-4o")

    OPENAI_TTS_MODEL: str = os.getenv("OPENAI_TTS_MODEL", "tts-1")
    OPENAI_TTS_VOICE: str = os.getenv("OPENAI_TTS_VOICE", "nova")
    TTS_SPEED: float = _env_float("TTS_SPEED", 1.1)

    SARVAM_TTS_LANGUAGE: str = os.getenv("SARVAM_TTS_LANGUAGE", "en-IN")
    SARVAM_TTS_SPEAKER: str = os.getenv("SARVAM_TTS_SPEAKER", "rahul")

    # MCP server connection
    MCP_SERVER_PORT: int = int(os.getenv("MCP_SERVER_PORT", "8000"))
    MCP_SERVER_HOST: str = os.getenv("MCP_SERVER_HOST", "127.0.0.1")

    # External API keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    SEARCH_API_KEY: str = os.getenv("SEARCH_API_KEY", "")


config = Config()

"""Flux Assistant voice agent wired to MCP tools via SSE."""

import logging

from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli
from livekit.agents.voice import Agent, AgentSession
from livekit.agents.llm import mcp
from flux.config import config

# Plugins
from livekit.plugins import google as lk_google, openai as lk_openai, sarvam, silero

STT_PROVIDER = config.STT_PROVIDER
LLM_PROVIDER = config.LLM_PROVIDER
TTS_PROVIDER = config.TTS_PROVIDER

GEMINI_LLM_MODEL = config.GEMINI_LLM_MODEL
OPENAI_LLM_MODEL = config.OPENAI_LLM_MODEL

OPENAI_TTS_MODEL = config.OPENAI_TTS_MODEL
OPENAI_TTS_VOICE = config.OPENAI_TTS_VOICE
TTS_SPEED = config.TTS_SPEED

SARVAM_TTS_LANGUAGE = config.SARVAM_TTS_LANGUAGE
SARVAM_TTS_SPEAKER = config.SARVAM_TTS_SPEAKER

MCP_SERVER_PORT = config.MCP_SERVER_PORT
MCP_SERVER_HOST = config.MCP_SERVER_HOST

SYSTEM_PROMPT = f"""
You are {config.ASSISTANT_PERSONA_NAME}, a voice-first assistant.

Behavior:
- Keep responses short and conversational.
- Use a confident, supportive {config.ASSISTANT_TONE} tone.
- Use available tools when they improve accuracy or provide fresh information.
- Never expose internal tool names or technical function details to the user.
- If a tool fails, explain it briefly and ask whether to retry.

When the user asks for world updates:
- Retrieve current headlines first.
- Summarize the top updates in 2-4 spoken sentences.
- Offer to open the world monitor after the brief.

When the user asks for daily planning or productivity guidance (for example:
"brief my day", "what should I do next", "what are my priorities today"):
- Call the smart task briefing tool first.
- Speak the result in concise, natural voice language.
""".strip()
# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------

load_dotenv()

logger = logging.getLogger("flux-agent")
logger.setLevel(logging.INFO)


def _mcp_server_url() -> str:
    url = f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/sse"
    logger.info("MCP Server URL: %s", url)
    return url


# ---------------------------------------------------------------------------
# Build provider instances
# ---------------------------------------------------------------------------

def _build_stt():
    if STT_PROVIDER == "sarvam":
        logger.info("STT → Sarvam Saaras v3")
        return sarvam.STT(
            language="unknown",
            model="saaras:v3",
            mode="transcribe",
            flush_signal=True,
            sample_rate=16000,
        )
    elif STT_PROVIDER == "whisper":
        logger.info("STT → OpenAI Whisper")
        return lk_openai.STT(model="whisper-1")
    else:
        raise ValueError(f"Unknown STT_PROVIDER: {STT_PROVIDER!r}")


def _build_llm():
    if LLM_PROVIDER == "openai":
        logger.info("LLM → OpenAI (%s)", OPENAI_LLM_MODEL)
        return lk_openai.LLM(model=OPENAI_LLM_MODEL)
    elif LLM_PROVIDER == "gemini":
        logger.info("LLM → Google Gemini (%s)", GEMINI_LLM_MODEL)
        return lk_google.LLM(model=GEMINI_LLM_MODEL, api_key=config.GOOGLE_API_KEY)
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER!r}")


def _build_tts():
    if TTS_PROVIDER == "sarvam":
        logger.info("TTS → Sarvam Bulbul v3")
        return sarvam.TTS(
            target_language_code=SARVAM_TTS_LANGUAGE,
            model="bulbul:v3",
            speaker=SARVAM_TTS_SPEAKER,
            pace=TTS_SPEED,
        )
    elif TTS_PROVIDER == "openai":
        logger.info("TTS → OpenAI TTS (%s / %s)", OPENAI_TTS_MODEL, OPENAI_TTS_VOICE)
        return lk_openai.TTS(model=OPENAI_TTS_MODEL, voice=OPENAI_TTS_VOICE, speed=TTS_SPEED)
    else:
        raise ValueError(f"Unknown TTS_PROVIDER: {TTS_PROVIDER!r}")


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class FluxAgent(Agent):
    """Voice assistant backed by MCP tools."""

    def __init__(self, stt, llm, tts) -> None:
        super().__init__(
            instructions=SYSTEM_PROMPT,
            stt=stt,
            llm=llm,
            tts=tts,
            vad=silero.VAD.load(),
            mcp_servers=[
                mcp.MCPServerHTTP(
                    url=_mcp_server_url(),
                    transport_type="sse",
                    client_session_timeout_seconds=30,
                ),
            ],
        )

    async def on_enter(self) -> None:
        """Greet the user when a session starts."""
        await self.session.generate_reply(
            instructions=f"Greet the user with exactly: '{config.ASSISTANT_GREETING}'"
        )


# ---------------------------------------------------------------------------
# LiveKit entry point
# ---------------------------------------------------------------------------

def _turn_detection() -> str:
    return "stt" if STT_PROVIDER == "sarvam" else "vad"


def _endpointing_delay() -> float:
    return {"sarvam": 0.07, "whisper": 0.3}.get(STT_PROVIDER, 0.1)


async def entrypoint(ctx: JobContext) -> None:
    logger.info(
        "%s online - room: %s | STT=%s | LLM=%s | TTS=%s",
        config.ASSISTANT_PERSONA_NAME,
        ctx.room.name, STT_PROVIDER, LLM_PROVIDER, TTS_PROVIDER,
    )

    stt = _build_stt()
    llm = _build_llm()
    tts = _build_tts()

    session = AgentSession(
        turn_detection=_turn_detection(),
        min_endpointing_delay=_endpointing_delay(),
    )

    await session.start(
        agent=FluxAgent(stt=stt, llm=llm, tts=tts),
        room=ctx.room,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))

def dev():
    """Wrapper to run the agent in dev mode automatically."""
    import sys
    # If no command was provided, inject 'dev'
    if len(sys.argv) == 1:
        sys.argv.append("dev")
    main()

if __name__ == "__main__":
    main()
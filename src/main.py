
import logging
from pathlib import Path

from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    cli,
    tts as agents_tts,
)

from livekit.plugins import deepgram, google, elevenlabs, silero


load_dotenv(override=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai-presales-voicebot")

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROMPT_FILE = PROJECT_DIR / "config" / "presale_prompt.txt"

with open(PROMPT_FILE, "r", encoding="utf-8") as file:
    PRESALES_INSTRUCTIONS = file.read()


class PresalesAgent(Agent):

    def __init__(self):
        super().__init__(
            instructions=(
                PRESALES_INSTRUCTIONS
                + "\nYou are allowed to communicate ONLY in English, Hindi, and Tamil."
                + "\nAutomatically identify the customer's language."
                + "\nRespond in the same supported language used by the customer."
                + "\nSwitch naturally between English, Hindi, and Tamil."
                + "\nIf the customer speaks another language, politely ask them to continue in English, Hindi, or Tamil."
                + "\nNever respond in any other language."
                + "\nKeep your answers short and conversational."
                + "\nAvoid unnecessary pauses, headings and line breaks."
                + "\nNever repeat the welcome greeting after the first greeting."
            )
        )

    async def on_enter(self):
        await self.session.generate_reply(
            instructions=(
                "This is your first and only welcome greeting. "
                "Say: Hello! Welcome to ABC Technologies Private Limited. "
                "I am your AI Presales Assistant. How can I help you today? "
                "After this greeting, continue the conversation naturally. "
                "Never repeat the welcome greeting."
            )
        )


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):

    logger.info("Starting AI Presales Voicebot...")

    await ctx.connect()

    elevenlabs_tts = elevenlabs.TTS(
        model="eleven_turbo_v2_5",
        voice_id="uddy7iknqZLWpdC36y4u",
        chunk_length_schedule=[50, 70, 90, 110],
    )

    # Use HTTP synthesis instead of ElevenLabs WebSocket streaming.
    speech_tts = agents_tts.StreamAdapter(
        tts=elevenlabs_tts,
    )

    session = AgentSession(
        stt=deepgram.STT(
            model="nova-3",
            language="multi",
        ),

        llm=google.LLM(
            model="gemini-3.5-flash-lite",
        ),

        tts=speech_tts,

        vad=silero.VAD.load(),

        turn_handling={
            "endpointing": {
                "min_delay": 0.5,
                "max_delay": 2.0,
            }
        },
    )

    await session.start(
        agent=PresalesAgent(),
        room=ctx.room,
    )

    logger.info("AI Presales Voicebot is ready!")


if __name__ == "__main__":
    cli.run_app(server)

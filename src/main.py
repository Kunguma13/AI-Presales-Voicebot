
import logging
import json
import uuid
import re

from pathlib import Path
from datetime import datetime, timezone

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


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv(override=True)


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROMPT_FILE = PROJECT_DIR / "config" / "presale_prompt.txt"

LOG_DIR = PROJECT_DIR / "logs"
CONVERSATION_DIR = LOG_DIR / "conversations"

LOG_DIR.mkdir(parents=True, exist_ok=True)
CONVERSATION_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# APPLICATION LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "voicebot.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ],
    force=True
)

logger = logging.getLogger("ai-presales-voicebot")


# --------------------------------------------------
# LOAD PRESALES PROMPT
# --------------------------------------------------

with open(PROMPT_FILE, "r", encoding="utf-8") as file:
    PRESALES_INSTRUCTIONS = file.read()


# --------------------------------------------------
# LOCAL LANGUAGE DETECTION
# No additional API calls
# --------------------------------------------------

def detect_language(text):

    if not text:
        return "unknown"

    # Tamil Unicode range
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"

    # Hindi Devanagari Unicode range
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"

    # English or Roman-script text
    if re.search(r"[a-zA-Z]", text):
        return "en"

    return "unknown"


# --------------------------------------------------
# LOCAL INTENT CLASSIFICATION
# --------------------------------------------------

def detect_intent(text):

    text = text.lower()

    if any(word in text for word in [
        "price", "pricing", "cost", "quotation",
        "quote", "demo", "buy", "purchase"
    ]):
        return "pricing_or_purchase_inquiry"

    if any(word in text for word in [
        "service", "services", "solution",
        "product", "features"
    ]):
        return "product_or_service_inquiry"

    if any(word in text for word in [
        "contact", "call me", "meeting",
        "appointment", "schedule"
    ]):
        return "contact_or_meeting_request"

    if any(word in text for word in [
        "company", "business", "industry",
        "employees", "requirement"
    ]):
        return "business_requirement_inquiry"

    return "general_presales_inquiry"


# --------------------------------------------------
# BASIC LOCAL ENTITY EXTRACTION
# --------------------------------------------------

def extract_entities(text):

    entities = {}

    patterns = {
        "customer_name": (
            r"(?:my name is|i am|this is)\s+([A-Za-z ]{2,40})"
        ),
        "company_name": (
            r"(?:company name is|company is|work at)\s+([A-Za-z0-9 &.-]{2,60})"
        ),
        "industry": (
            r"(?:industry is|we are in the)\s+([A-Za-z ]{2,40})"
        ),
        "company_size": (
            r"(\d+)\s*(?:employees|people|staff|workers)"
        )
    }

    for key, pattern in patterns.items():

        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            entities[key] = match.group(1).strip()

    return entities


# --------------------------------------------------
# BASIC LOCAL SENTIMENT CLASSIFICATION
# --------------------------------------------------

def detect_sentiment(text):

    text = text.lower()

    positive_words = [
        "good", "great", "excellent", "happy",
        "thanks", "thank you", "interested",
        "helpful", "wonderful"
    ]

    negative_words = [
        "bad", "poor", "angry", "problem",
        "issue", "disappointed", "not satisfied",
        "unhappy"
    ]

    positive_count = sum(
        word in text for word in positive_words
    )

    negative_count = sum(
        word in text for word in negative_words
    )

    if positive_count > negative_count:
        return "positive"

    if negative_count > positive_count:
        return "negative"

    return "neutral"


# --------------------------------------------------
# PRESALES AI AGENT
# --------------------------------------------------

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


# --------------------------------------------------
# LIVEKIT AGENT SERVER
# --------------------------------------------------

server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):

    logger.info("Starting AI Presales Voicebot...")

    await ctx.connect()

    # --------------------------------------------------
    # CONVERSATION CONTEXT OBJECT
    # --------------------------------------------------

    conversation_id = str(uuid.uuid4())

    conversation_file = (
        CONVERSATION_DIR / f"{conversation_id}.json"
    )

    conversation_data = {
        "conversation_id": conversation_id,
        "current_language": None,
        "language_history": [],
        "user_intent": None,
        "entities_extracted": {},
        "conversation_history": [],
        "scenario": "presale",
        "conversation_start_time": datetime.now(
            timezone.utc
        ).isoformat(),
        "turn_count": 0,
        "sentiment": "neutral"
    }

    # --------------------------------------------------
    # SAVE CONVERSATION
    # --------------------------------------------------

    def save_conversation():

        try:
            with open(
                conversation_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    conversation_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

        except Exception:
            logger.exception("Failed to save conversation.")

    save_conversation()

    logger.info(
        "Conversation started | ID: %s",
        conversation_id
    )

    # --------------------------------------------------
    # ELEVENLABS TTS
    # --------------------------------------------------

    elevenlabs_tts = elevenlabs.TTS(
        model="eleven_turbo_v2_5",
        voice_id="uddy7iknqZLWpdC36y4u",
        chunk_length_schedule=[50, 70, 90, 110],
    )

    speech_tts = agents_tts.StreamAdapter(
        tts=elevenlabs_tts,
    )

    # --------------------------------------------------
    # AGENT SESSION
    # --------------------------------------------------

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

    # --------------------------------------------------
    # CONVERSATION MESSAGE LOGGING
    # --------------------------------------------------

    @session.on("conversation_item_added")
    def on_conversation_item_added(event):

        item = event.item

        role = getattr(item, "role", None)

        if hasattr(role, "value"):
            role = role.value

        if role not in ("user", "assistant"):
            return

        message_text = item.text_content or ""

        # Detect language from message text
        language = detect_language(message_text)

        if role == "user":

            conversation_data["turn_count"] += 1

            if language != "unknown":

                conversation_data["current_language"] = language

                if (
                    not conversation_data["language_history"]
                    or conversation_data["language_history"][-1] != language
                ):
                    conversation_data["language_history"].append(
                        language
                    )

            # Update intent using local rules
            conversation_data["user_intent"] = detect_intent(
                message_text
            )

            # Update extracted entities
            extracted = extract_entities(message_text)

            conversation_data["entities_extracted"].update(
                extracted
            )

            # Update sentiment using local rules
            conversation_data["sentiment"] = detect_sentiment(
                message_text
            )

        # Store conversation message
        message = {
            "role": role,
            "content": message_text,
            "language": language
        }

        conversation_data["conversation_history"].append(
            message
        )

        # Save immediately after every message
        save_conversation()

        logger.info(
            "Message saved | Role: %s | Language: %s",
            role,
            language
        )

    # --------------------------------------------------
    # START AGENT
    # --------------------------------------------------

    try:

        await session.start(
            agent=PresalesAgent(),
            room=ctx.room,
        )

        logger.info(
            "AI Presales Voicebot is ready! | ID: %s",
            conversation_id
        )

    except Exception:

        logger.exception(
            "Error while starting the voicebot."
        )

        raise


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    logger.info("Launching AI Presales Voicebot...")

    cli.run_app(server)

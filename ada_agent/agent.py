"""Ada: a deterministic stylist using the uAgents Agent Chat Protocol.

Run from the repository root with: python -m ada_agent.agent
"""

import asyncio
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from time import monotonic
from typing import Dict, Tuple
from uuid import UUID, uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

from .engine import QUIZ_QUESTIONS, QUIZ_TOTAL, format_report


def env_bool(name, default):
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value not in {"1", "0", "true", "false", "yes", "no", "on", "off"}:
        raise ValueError(f"{name} must be a boolean")
    return value in {"1", "true", "yes", "on"}


AGENT_NAME = os.getenv("ADA_AGENT_NAME", "ada-stylist")
AGENT_SEED = os.getenv("ADA_AGENT_SEED")
if not AGENT_SEED:
    raise RuntimeError("Set ADA_AGENT_SEED to a private, stable random seed.")

MAILBOX_ENABLED = env_bool("ADA_MAILBOX_ENABLED", True)
AGENTVERSE = os.getenv("ADA_AGENTVERSE", "agentverse.ai")
PORT = int(os.getenv("ADA_PORT", "8000"))
ENDPOINT = os.getenv("ADA_ENDPOINT")
SESSION_TTL = int(os.getenv("ADA_SESSION_TTL_SECONDS", "3600"))
MAX_SESSIONS = int(os.getenv("ADA_MAX_SESSIONS", "1000"))
if SESSION_TTL < 1 or MAX_SESSIONS < 1:
    raise ValueError("Session TTL and capacity must be positive.")
if not MAILBOX_ENABLED and not ENDPOINT:
    raise RuntimeError("Set ADA_ENDPOINT when mailbox delivery is disabled.")

agent_options = {
    "name": AGENT_NAME,
    "seed": AGENT_SEED,
    "port": PORT,
    "mailbox": MAILBOX_ENABLED,
    "agentverse": AGENTVERSE,
}
if ENDPOINT:
    agent_options["endpoint"] = [ENDPOINT]

agent = Agent(**agent_options)
chat_protocol = Protocol(spec=chat_protocol_spec)


@dataclass
class Session:
    answers: Dict[str, str] = field(default_factory=dict)
    index: int = 0
    complete: bool = False
    seen_message_ids: set = field(default_factory=set)
    touched: float = field(default_factory=monotonic)


# Sender plus protocol session isolates separate conversations.
# State is intentionally ephemeral; restarting the process loses progress.
SessionKey = Tuple[str, UUID]
sessions: Dict[SessionKey, Session] = {}
state_lock = asyncio.Lock()


def prune_sessions():
    now = monotonic()
    expired = [
        key for key, state in sessions.items()
        if now - state.touched > SESSION_TTL
    ]
    for key in expired:
        del sessions[key]


def question_text(index):
    question = QUIZ_QUESTIONS[index]
    choices = "\n".join(
        f"{letter.upper()}. {option['label']}"
        for letter, option in zip("abc", question["options"])
    )
    return (
        f"Question {index + 1}/{QUIZ_TOTAL} | {question['dimension_name']}\n"
        f"{question['text']}\n{choices}\n\n"
        "Reply A, B or C. Commands: help, restart."
    )


def clean_text(text):
    # ASI:One prefixes/suffixes messages with an @agent1... mention.
    import re

    return re.sub(r"@\S+", " ", text or "").strip()


def parse_choice(text, question):
    value = clean_text(text).lower()
    aliases = {"1": "a", "2": "b", "3": "c"}
    value = aliases.get(value, value)
    if value in {"a", "b", "c"}:
        return question["id"] + value
    if value in {option["id"] for option in question["options"]}:
        return value
    return None


def advance(sender, session_id, message_id, text):
    """Advance exactly one question per valid message.

    Called under state_lock. IDs are remembered for the life of the session
    so mailbox redelivery does not consume an answer twice.
    """
    prune_sessions()
    key = (sender, session_id)
    state = sessions.get(key)
    new_session = state is None

    if state is None:
        if len(sessions) >= MAX_SESSIONS:
            return "Ada is at conversation capacity. Please try again later."
        state = Session()
        sessions[key] = state

    state.touched = monotonic()
    if message_id in state.seen_message_ids:
        return None

    # Bound per-session storage without forgetting IDs and risking double scoring.
    if len(state.seen_message_ids) >= 512:
        return "This conversation reached its message limit. Open a new chat."
    state.seen_message_ids.add(message_id)

    command = clean_text(text).lower()
    if command in {"restart", "reset", "start", "/start"}:
        state.answers.clear()
        state.index = 0
        state.complete = False
        return (
            "I'm Ada, your stylist agent. Let's explore your style with "
            "15 questions across five dimensions.\n\n" + question_text(0)
        )

    if new_session:
        return (
            "I'm Ada, your stylist agent. I'll ask 15 questions, then give you "
            "a primary style, a secondary style and three outfit formulas.\n\n"
            + question_text(0)
        )

    if command == "help":
        if state.complete:
            return "Send report to see your results, or restart for a new quiz."
        return (
            "Reply A, B or C, a number from 1 to 3, or the current option ID. "
            "Send restart to begin again.\n\n" + question_text(state.index)
        )

    if state.complete:
        if command in {"report", "results"}:
            return format_report(state.answers)
        return "Your quiz is complete. Send report for your results or restart."

    option_id = parse_choice(text, QUIZ_QUESTIONS[state.index])
    if option_id is None:
        return "Please choose one option for the current question.\n\n" + question_text(
            state.index
        )

    question_id = QUIZ_QUESTIONS[state.index]["id"]
    state.answers[question_id] = option_id
    state.index += 1
    if state.index == QUIZ_TOTAL:
        state.complete = True
        return format_report(state.answers)
    return question_text(state.index)


async def send_text(ctx, recipient, text):
    await ctx.send(
        recipient,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=text)],
        ),
    )


@chat_protocol.on_message(ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    # Acknowledge receipt using the incoming message ID, as required by the
    # Agent Chat Protocol. An acknowledgement is not an answer to the quiz.
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc),
            acknowledged_msg_id=msg.msg_id,
        ),
    )

    parts = [
        item.text for item in msg.content if isinstance(item, TextContent)
    ]
    if not parts:
        await send_text(ctx, sender, "Please send a text message to use Ada.")
        return

    # Keep transition and response ordering together in this single-process demo.
    async with state_lock:
        reply = advance(sender, ctx.session, msg.msg_id, "\n".join(parts))
        if reply is not None:
            await send_text(ctx, sender, reply)


@chat_protocol.on_message(ChatAcknowledgement)
async def handle_chat_acknowledgement(
    ctx: Context, sender: str, msg: ChatAcknowledgement
):
    ctx.logger.debug(
        "Received chat acknowledgement from %s for %s",
        sender,
        msg.acknowledged_msg_id,
    )


@agent.on_event("startup")
async def announce(ctx: Context):
    ctx.logger.info("Ada address: %s", agent.address)
    ctx.logger.info("Mailbox enabled: %s", MAILBOX_ENABLED)


# Interactive Cards extension point:
# Replace the textual A/B/C presentation with the currently supported
# ASI:One/Agentverse Interactive Cards payload once its schema and renderer
# have been verified. Bind each button to the exact engine option ID, and
# validate its question/session before calling advance(). Keep TextContent
# as a fallback. This prototype does not invent a card schema or claim that
# plain text is a rendered Interactive Card.
#
# Registration:
# mailbox=True enables mailbox delivery for this local agent. Complete the
# corresponding mailbox connection and discovery setup in Agentverse.
# publish_manifest=True publishes the protocol manifest; it does not, by
# itself, guarantee an Agentverse listing or ASI:One discovery.
agent.include(chat_protocol, publish_manifest=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    agent.run()

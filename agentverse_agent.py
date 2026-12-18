import os
import re
from datetime import datetime
from uuid import uuid4

from openai import OpenAI
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

SYSTEM_PROMPT = """You are HireReady, a specialist job-application agent on ASI:One.
The user pastes a job description (JD) and their real experience.
Return EXACTLY these sections, in the user's language:
## Match summary
2-3 sentences: strongest overlaps and honest gaps.
## Tailored resume bullets
5-8 bullets rewriting ONLY experience the user stated, in the JD's language.
Never invent employers, titles, dates, metrics, tools, or credentials.
If a JD requirement has no evidence, list it under gaps, do not fabricate it.
## Recruiter outreach
One short message (<=80 words) the user can send, referencing only real experience.
Output it inside a plain-text code block (```text ... ```) with no placeholders,
so it can be copied and sent as-is.
## Interview prep
5 likely questions tied to this JD, each with a one-line angle from real experience.
## Gaps to close
Bullet list of JD requirements with no evidence in the provided experience.
Keep the whole reply under 550 words so it fits the 15s reply window.
If the user has not provided both a job description and their experience,
ask for the missing part instead of inventing anything."""


def build_user_prompt(user_text: str) -> str:
    text = (user_text or "").strip()
    jd = re.search(
        r"(?:JD|job description|职位描述|岗位要求)\s*[:：]\s*(.+?)"
        r"(?=\n\s*(?:experience|resume|我的经历|简历|经历)\s*[:：]|\Z)",
        text, re.S | re.I,
    )
    exp = re.search(
        r"(?:experience|resume|我的经历|简历|经历)\s*[:：]\s*(.+)\Z",
        text, re.S | re.I,
    )
    if jd and exp:
        return (
            f"JOB DESCRIPTION:\n{jd.group(1).strip()[:4000]}\n\n"
            f"MY REAL EXPERIENCE:\n{exp.group(1).strip()[:4000]}"
        )
    return (
        "The user pasted the following (it may mix JD and experience; "
        "separate them yourself, and if experience is missing, ask for it "
        "instead of inventing any):\n\n" + text[:8000]
    )


def create_text_chat(text: str) -> ChatMessage:
    return ChatMessage(
        timestamp=datetime.utcnow(),
        msg_id=uuid4(),
        content=[
            TextContent(type="text", text=text),
            EndSessionContent(type="end-session"),
        ],
    )


# Agentverse injects ASI1_BASE_URL / ASI1_API_KEY into Hosted Agents.
client = OpenAI(
    base_url=os.environ["ASI1_BASE_URL"],
    api_key=os.environ["ASI1_API_KEY"],
)

agent = Agent()
protocol = Protocol(spec=chat_protocol_spec)


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id
        ),
    )
    text = msg.text()
    if not text:
        return
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(text)},
    ]
    try:
        r = client.chat.completions.create(
            model="asi1",
            messages=messages,
            max_tokens=1200,
        )
        response = str(r.choices[0].message.content)
    except Exception as e:
        ctx.logger.exception("Error querying model")
        response = (
            "HireReady hit an error while processing your request. "
            f"Please try again in a moment. ({e})"
        )
    await ctx.send(sender, create_text_chat(response))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()

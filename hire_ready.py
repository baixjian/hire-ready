"""HireReady specialist logic for Merry Shipmas Fetch.ai agent.

Drop-in for shipmas-starter fetch-agent: in agent.py, replace
run_specialist_task body with:
    from hire_ready import run_hire_ready
    return await run_hire_ready(user_text, history=history)
Uses starter's llm_client.complete_sync (Nebius Token Factory primary,
OpenAI fallback) -- no ASI_ONE_API_KEY is read by the starter.
"""
from __future__ import annotations
import asyncio, re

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
One short message (<=90 words) the user can send, referencing only real experience.
## Interview prep
5 likely questions tied to this JD, each with a one-line angle from real experience.
## Gaps to close
Bullet list of JD requirements with no evidence in the provided experience.
Keep the whole reply under 650 words so it fits the 15s reply window."""

def build_user_prompt(user_text: str) -> str:
    text = (user_text or "").strip()
    # Accept labelled input or free-form paste.
    jd = re.search(r"(?:JD|job description|职位描述|岗位要求)\s*[:：]\s*(.+?)(?=\n\s*(?:experience|resume|我的经历|简历|经历)\s*[:：]|\Z)", text, re.S|re.I)
    exp = re.search(r"(?:experience|resume|我的经历|简历|经历)\s*[:：]\s*(.+)\Z", text, re.S|re.I)
    if jd and exp:
        return f"JOB DESCRIPTION:\n{jd.group(1).strip()[:4000]}\n\nMY REAL EXPERIENCE:\n{exp.group(1).strip()[:4000]}"
    return ("The user pasted the following (it may mix JD and experience; "
            "separate them yourself, and if experience is missing, ask for it "
            "instead of inventing any):\n\n" + text[:8000])

async def run_hire_ready(user_text: str, *, history=None) -> dict:
    from llm_client import complete_sync  # starter module, same folder
    return await asyncio.to_thread(
        complete_sync, build_user_prompt(user_text),
        system_prompt=SYSTEM_PROMPT, history=history)

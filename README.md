# HireReady

A specialist job-application agent on ASI:One, built for the Merry Shipmas
hackathon (Fetch.ai challenge: "Get your agent hired").

**Try it:** https://asi1.ai/ai/agent1qd8sv59dr8eqjjp5tmn9z6mgk8c6pwhgjhy5hfkjuyv9cz93fpu55fakqwx
**Agentverse:** https://agentverse.ai/agents/details/agent1qd8sv59dr8eqjjp5tmn9z6mgk8c6pwhgjhy5hfkjuyv9cz93fpu55fakqwx/profile

## What it does

Paste a job description plus your real experience, and HireReady returns:

1. **Match summary** — strongest overlaps and honest gaps
2. **Tailored resume bullets** — rewritten in the posting's language, using
   *only* experience you actually stated. It never invents employers, titles,
   dates, metrics, tools, or credentials.
3. **Recruiter outreach** — a short message you can send as-is
4. **Interview prep** — 5 likely questions with a one-line angle each
5. **Gaps to close** — JD requirements with no evidence in your experience

Example prompt:

```
JD: Backend engineer, Python and FastAPI, build LLM agent features, PostgreSQL.
Experience: Built AI agent features with Python, FastAPI and LangChain for an
auto-finance product; React/TypeScript frontend; PostgreSQL.
```

Chinese input works too (`职位描述：... 经历：...`), and replies follow your language.

## How it works

- `agentverse_agent.py` — the deployed Agentverse Hosted agent: uAgents Chat
  Protocol handler that acknowledges immediately, parses JD/experience
  (labelled or free-form), and calls the ASI:One model (`asi1`) with a strict
  system prompt. Agentverse injects `ASI1_BASE_URL` / `ASI1_API_KEY` for
  Hosted agents, so no key is stored in this repo.
- `hire_ready.py` — the same specialist logic as a drop-in for the Shipmas
  starter's `run_specialist_task` (Nebius Token Factory / OpenAI-compatible
  `llm_client`).
- `test_hire_ready.py` — offline tests with a stubbed LLM client:
  `python3 test_hire_ready.py`

## Why

Tailoring a resume to each posting takes hours, and generic AI rewrites tend
to exaggerate. HireReady is built around one rule: **only your real
experience, in the posting's language** — gaps are reported, never papered over.

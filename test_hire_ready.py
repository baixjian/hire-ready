import sys, types
# stub llm_client so logic tests run with no key / no network
stub = types.ModuleType("llm_client")
stub.complete_sync = lambda prompt, system_prompt=None, history=None: {
    "text": prompt, "model": "stub", "latency_ms": 1}
sys.modules["llm_client"] = stub
import asyncio
from hire_ready import build_user_prompt, run_hire_ready, SYSTEM_PROMPT

p = build_user_prompt("JD: Python FastAPI role\n经历: 3 years React, built AI agent")
assert "JOB DESCRIPTION" in p and "FastAPI" in p and "React" in p, p
p2 = build_user_prompt("just some text")
assert "separate them yourself" in p2
assert "Never invent" in SYSTEM_PROMPT
r = asyncio.run(run_hire_ready("JD: Go dev\nExperience: Go 2y"))
assert r["model"] == "stub" and "Go dev" in r["text"]
print("hire_ready tests OK")

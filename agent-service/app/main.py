"""The agent service: the 4 endpoints the Express API calls. This contract stays the same all week.

  POST /runs               start a run           (Express sends question + user_id + role, never the JWT)
  GET  /runs/{id}/stream   stream each step      (server-sent events; Express passes them to React)
  POST /runs/{id}/approve  approve risky action  (Day 3: resumes the paused LangGraph run)
  GET  /runs/{id}/trace    tokens, cost, latency per step, plus audit rows and checkpoints

Day 3: POST /runs runs the LangGraph agent (app/agent_graph.py). A run that wants the risky action
stops with status "awaiting_approval"; POST /runs/{id}/approve resumes it from its checkpoint.

Run it:  uvicorn app.main:app --port 8001 --reload   (from agent-service/)
JS view: FastAPI is to Python what Express is to Node; Pydantic models are like zod schemas.
"""
import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

import time

from langgraph.types import Command

from . import audit, config, runs
from .agent_graph import APPROVER_ROLES, get_graph, initial_state
from .llm import LLMClient
from .project import load_project
from .guardrails import scan_text
from .supervisor_graph import run_specialists

app = FastAPI(title="L10 Sales Proposal Agent", version="day5")
SLM, LLM = LLMClient("slm"), LLMClient("llm")   # still used by Day 2 tools (compare, router demos)


class RunRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    user_id: str = Field(min_length=1)
    role: str = Field(min_length=1)


class ApproveRequest(BaseModel):
    decision: str = Field(pattern="^(approve|reject|edit)$")
    user_id: str
    role: str
    edit: dict | None = None


@app.get("/health")
def health():
    project = load_project()
    return {"status": "ok", "mode": config.MODE, "project": project.id, "day": "day5"}


@app.get("/project")
def project_info():
    p = load_project()
    return {"id": p.id, "name": p.name, "summary": p.summary, "labels": p.label_names,
            "roles": list(p.roles.keys()), "risky_action": p.risky_action, "router": p.router}


def _cfg(run_id):
    return {"configurable": {"thread_id": run_id}}


def _drive(run_id: str, payload) -> dict:
    """Run the graph until it ends or pauses; turn each node update into a Day 2-style step."""
    graph, steps, pending = get_graph(), [], None
    t0 = time.perf_counter()
    for update in graph.stream(payload, _cfg(run_id), stream_mode="updates", durability="sync"):
        for node, delta in update.items():
            if node == "__interrupt__":
                pending = delta[0].value
                continue
            msgs = delta.get("messages", [])
            tokens = sum((getattr(m, "usage_metadata", None) or {}).get("total_tokens", 0) for m in msgs)
            steps.append({"name": node, "tokens": tokens, "cost_usd": round(tokens * 0.000005, 6),
                          "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "models": [],
                          "tool_calls": [c for m in msgs for c in (getattr(m, "tool_calls", None) or [])],
                          "tool_results": [{"tool": m.name, "content": m.content} for m in msgs if m.type == "tool"],
                          "output": next((m.content for m in msgs if m.type == "ai" and m.content), "")})
            t0 = time.perf_counter()
    state = graph.get_state(_cfg(run_id))
    status = "awaiting_approval" if pending else "completed"
    answer = (f"Waiting for a manager to approve {pending['action']}." if pending
              else state.values["messages"][-1].content)
    return {"status": status, "steps": steps, "answer": answer, "pending": pending}


def _result(run):
    model = "agent:" + ("mock" if config.MODE != "live" else config.LLM_MODEL)
    tool_steps = sum(len(s.get("tool_calls", [])) for s in run.get("steps", []))
    route = {"label": "agent", "model_used": "llm", "confidence": 1.0,
             "reason": f"LangGraph agent: {tool_steps} tool calls" + (", paused for approval" if run.get("pending") else "")}
    return {"run_id": run["run_id"], "status": run["status"], "answer": run.get("answer"), "model": model,
            "route": route, "pending": run.get("pending"), **_totals(run)}


@app.post("/runs")
def start_run(req: RunRequest):
    project = load_project()
    if req.role not in project.roles:
        raise HTTPException(403, f"Role '{req.role}' is not defined in {project.id}/project.yaml")
    guardrail = scan_text(req.question, project.pii_fields)
    if not guardrail.allowed:
        run = runs.create(req.user_id, req.role, req.question)
        audit.write({"run_id": run["run_id"], "user_id": req.user_id, "role": req.role},
                    "guardrail_blocked", code=guardrail.code, message=guardrail.message)
        return _result(runs.update(run["run_id"], status="blocked",
                                  answer=guardrail.message, pending=None, steps=[],
                                  route={"label": "blocked", "model_used": "none"}))
    run = runs.create(req.user_id, req.role, req.question)
    try:
        specialist_plan = run_specialists(req.question)
        out = _drive(run["run_id"], initial_state(
            req.question, run["run_id"], req.user_id, req.role, specialist_plan["route"]))
        out["steps"] = specialist_plan["steps"] + out["steps"]
    except Exception as exc:  # keep the error visible to Express and React
        runs.update(run["run_id"], status="failed", error=str(exc))
        raise HTTPException(502, f"Run failed: {exc}")
    return _result(runs.update(run["run_id"], **out, route={"label": "agent", "model_used": "llm"}))


@app.get("/runs/{run_id}/stream")
def stream_run(run_id: str):
    run = _get(run_id)

    def events():
        for step in run["steps"]:
            yield f"event: step\ndata: {json.dumps(step, default=str)}\n\n"
        if run["status"] == "awaiting_approval":
            yield f"event: paused\ndata: {json.dumps({'status': run['status'], 'pending': run['pending']}, default=str)}\n\n"
        yield f"event: done\ndata: {json.dumps({'status': run['status'], 'answer': run.get('answer')})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@app.post("/runs/{run_id}/approve")
def approve(run_id: str, req: ApproveRequest):
    run = _get(run_id)
    if run["status"] != "awaiting_approval":
        raise HTTPException(409, f"Run {run_id} is {run['status']}, not waiting for approval")
    if req.role not in APPROVER_ROLES:   # RBAC check in the agent too (Express checks first)
        audit.write({"run_id": run_id, "user_id": req.user_id, "role": req.role}, "approval_denied_rbac")
        raise HTTPException(403, f"Role '{req.role}' cannot approve")
    out = _drive(run_id, Command(resume=req.model_dump()))
    done = runs.update(run_id, status=out["status"], answer=out["answer"], pending=out["pending"],
                       steps=run["steps"] + out["steps"], decided_by=req.user_id)
    return _result(done)


@app.get("/runs/{run_id}/trace")
def trace(run_id: str):
    run = _get(run_id)
    graph = get_graph()
    checkpoints = [{"step": s.metadata.get("step"), "next": list(s.next),
                    "checkpoint_id": s.config["configurable"]["checkpoint_id"]}
                   for s in graph.get_state_history(_cfg(run_id))]
    return {"run_id": run_id, "status": run["status"], "question": run["question"], "route": run.get("route"),
            "steps": run["steps"], "pending": run.get("pending"), "audit": audit.read(run_id),
            "checkpoints": checkpoints, **_totals(run)}


def _get(run_id):
    run = runs.get(run_id)
    if run:
        return run
    # After an agent restart the in-memory registry is empty, but the checkpoint is on disk: rebuild from it.
    snap = get_graph().get_state(_cfg(run_id))
    if not snap.values:
        raise HTTPException(404, f"Run {run_id} not found")
    pending = snap.tasks[0].interrupts[0].value if snap.next == ("approval",) and snap.tasks and snap.tasks[0].interrupts else None
    v = snap.values
    restored = {"run_id": run_id, "user_id": v.get("user_id"), "role": v.get("role"),
                "question": v["messages"][0].content, "steps": [], "pending": pending,
                "status": "awaiting_approval" if pending else "completed",
                "answer": None if pending else v["messages"][-1].content}
    runs.restore(restored)
    return restored


def _totals(run):
    steps = run.get("steps", [])
    return {"tokens": sum(s["tokens"] for s in steps),
            "cost_usd": round(sum(s["cost_usd"] for s in steps), 6),
            "latency_ms": round(sum(s["latency_ms"] for s in steps), 1),
            "simulated": config.MODE == "mock"}

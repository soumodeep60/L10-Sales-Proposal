"""Day 3 automated checks (progress/checks.yaml). Run: pytest tests/day3 -q   (mock mode, no keys)."""
import importlib
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app import agent_graph, audit
from app.main import app
from app.project import load_project
from app.tools_loader import load_tools

client = TestClient(app)
PROJECT = load_project()


def action_question():
    """A question that should lead to the risky action. CHANGE in your project if needed:
    add a question to questions.jsonl with "needs_approval": true and it is used here."""
    flagged = [q["question"] for q in PROJECT.questions if q.get("needs_approval")]
    if flagged:
        return flagged[0]
    if PROJECT.id == "sales-proposal":
        return "Draft and send the Acme Bank cloud migration proposal"
    return f"Please {PROJECT.risky_action.replace('_', ' ')} for this case"


def start(question, role="analyst", user="u-analyst"):
    r = client.post("/runs", json={"question": question, "user_id": user, "role": role})
    assert r.status_code == 200, r.text
    return r.json()


def test_agent_completes_three_sample_requests():
    for q in PROJECT.questions[:3]:
        body = start(q["question"])
        assert body["status"] in ("completed", "awaiting_approval")
        assert body["answer"]
        trace = client.get(f"/runs/{body['run_id']}/trace").json()
        assert any(s.get("tool_calls") for s in trace["steps"]), "the agent should call at least one tool"


def test_at_least_three_tools_with_pydantic_schemas():
    _, tools, _ = load_tools()
    with_schema = [t for t in tools if isinstance(t.args_schema, type) and issubclass(t.args_schema, BaseModel)]
    assert len(with_schema) >= 3
    assert tools[-1].name == PROJECT.risky_action, "the risky tool must be last and match project.yaml"


def test_tools_return_errors_as_data():
    _, tools, _ = load_tools()
    read_tools = [t for t in tools if t.name != PROJECT.risky_action]
    for t in read_tools:
        fields = t.args_schema.model_json_schema().get("properties", {})
        args = {k: "ZZZ-000-unknown" for k in fields}
        try:
            out = json.loads(t.invoke(args))
        except Exception as exc:  # a validation error is fine too: the graph turns it into data
            assert "validation" in type(exc).__name__.lower() or "value" in type(exc).__name__.lower()
            continue
        assert "ok" in out


def test_risky_tool_returns_awaiting_approval():
    body = start(action_question())
    assert body["status"] == "awaiting_approval"
    assert body["pending"]["action"] == PROJECT.risky_action


def test_manager_approve_resumes_the_run():
    body = start(action_question())
    r = client.post(f"/runs/{body['run_id']}/approve", json={"decision": "approve", "user_id": "u-manager", "role": "manager"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "completed"
    tools_run = [row["tool"] for row in audit.read(body["run_id"]) if row["event"] == "tool_call"]
    assert PROJECT.risky_action in tools_run


def test_analyst_approve_is_refused_by_the_agent():
    body = start(action_question())
    r = client.post(f"/runs/{body['run_id']}/approve", json={"decision": "approve", "user_id": "u-analyst", "role": "analyst"})
    assert r.status_code == 403


def test_reject_does_not_run_the_risky_tool():
    body = start(action_question())
    r = client.post(f"/runs/{body['run_id']}/approve", json={"decision": "reject", "user_id": "u-manager", "role": "manager"})
    assert r.status_code == 200
    tools_run = [row["tool"] for row in audit.read(body["run_id"]) if row["event"] == "tool_call"]
    assert PROJECT.risky_action not in tools_run


def test_audit_row_for_every_tool_call_and_approval():
    body = start(action_question())
    client.post(f"/runs/{body['run_id']}/approve", json={"decision": "approve", "user_id": "u-manager", "role": "manager"})
    events = [r["event"] for r in audit.read(body["run_id"])]
    assert "model_call" in events and "tool_call" in events and "approval_decision" in events


def test_checkpoint_survives_an_agent_restart():
    from app import main, runs
    body = start(action_question())
    runs._runs.clear()                      # the in-memory registry is lost on restart...
    agent_graph.get_graph.cache_clear()     # ...and the graph object too
    r = client.post(f"/runs/{body['run_id']}/approve", json={"decision": "approve", "user_id": "u-manager", "role": "manager"})
    assert r.status_code == 200, r.text     # ...but the checkpoint on disk lets the run resume
    assert r.json()["status"] == "completed"

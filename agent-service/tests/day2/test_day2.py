"""Day 2 acceptance tests. The progress tracker and the evaluator run these by name."""
import csv

from fastapi.testclient import TestClient

from app import config
from app.compare import COLUMNS, run_comparison
from app.llm import ContextOverflowError, LLMClient
from app.main import app
from app.project import load_project
from app.router import route

client = TestClient(app)


def test_endpoint_switch_by_base_url(monkeypatch):
    """Check 1: the model is chosen by base URL and model name only."""
    monkeypatch.setattr(config, "SLM_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.setattr(config, "SLM_MODEL", "phi3:mini")
    slm = LLMClient("slm", mode="live")
    live = slm.client()
    assert str(live.base_url).startswith("http://localhost:11434/v1")
    assert slm.model == "phi3:mini"
    mock = LLMClient("slm", mode="mock").chat([{"role": "user", "content": "hello"}])
    assert mock.text and mock.tokens_in > 0 and mock.simulated


def test_comparison_csv_has_20_rows(tmp_path):
    """Check 2: SLM vs LLM comparison on the project's 20 questions."""
    rows, summary = run_comparison(out_dir=tmp_path)
    with open(tmp_path / "day2_comparison.csv", encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    assert len(data) == 20
    assert set(COLUMNS) <= set(data[0].keys())
    assert summary["questions"] == 20


def test_router_accuracy_at_least_80_percent():
    """Check 3: router labels at least 80% of the labelled set correctly."""
    project = load_project()
    slm, llm = LLMClient("slm"), LLMClient("llm")
    correct = sum(route(q["question"], project, slm, llm, q["label"])["label"] == q["label"]
                  for q in project.questions)
    assert correct / len(project.questions) >= 0.8


def test_hard_cases_fall_back_to_llm():
    """Check 4: low-confidence or 'other' requests go to the LLM."""
    project = load_project()
    slm, llm = LLMClient("slm"), LLMClient("llm")
    off_topic = next(q for q in project.questions if q["label"] == "other")
    decision = route(off_topic["question"], project, slm, llm, off_topic["label"])
    assert decision["model_used"] == "llm"
    assert "Fell back" in decision["reason"]


def test_four_endpoints_contract():
    """The 4-endpoint contract Express depends on."""
    run = client.post("/runs", json={"question": load_project().questions[0]["question"],
                                     "user_id": "u-analyst", "role": "analyst"})
    assert run.status_code == 200, run.text
    body = run.json()
    for key in ("run_id", "answer", "model", "tokens", "latency_ms", "route"):
        assert key in body
    stream = client.get(f"/runs/{body['run_id']}/stream")
    assert "event: step" in stream.text and "event: done" in stream.text
    trace = client.get(f"/runs/{body['run_id']}/trace").json()
    assert trace["steps"]                       # Day 3: the steps are the agent's nodes (agent, tools, ...)
    approve = client.post(f"/runs/{body['run_id']}/approve",
                          json={"decision": "approve", "user_id": "u-manager", "role": "manager"})
    assert approve.status_code == 409          # Day 3: only a run waiting for approval can be approved


def test_unknown_role_is_refused():
    r = client.post("/runs", json={"question": "hello there", "user_id": "x", "role": "admin"})
    assert r.status_code == 403


def test_context_window_overflow_is_blocked():
    """Demo 1: prompts longer than the SLM context window are stopped before the call."""
    slm = LLMClient("slm")
    try:
        slm.chat([{"role": "user", "content": "word " * 20000}])
        raised = False
    except ContextOverflowError:
        raised = True
    assert raised


def test_temperature_zero_is_repeatable():
    slm = LLMClient("slm")
    outs = {slm.chat([{"role": "user", "content": "Summarise the policy"}], temperature=0, sample_id=i).text
            for i in range(3)}
    assert len(outs) == 1


def test_embeddings_rank_meaning_over_words():
    """Demo 1b: similar meaning scores higher than shared topic words."""
    from app.embeddings import cosine, embed
    a, b, c = embed(["How many leave days do I have left?", "What is my remaining holiday balance?",
                     "The printer on floor 4 shows an error"])
    assert cosine(a, b) > 0.7
    assert cosine(a, c) < 0.3


def test_threshold_change_is_seen_by_comparison(tmp_path):
    """A lower threshold keeps more requests on the SLM (the Day 2 tuning exercise)."""
    p = load_project()
    original = p.router["confidence_threshold"]
    try:
        p.router["confidence_threshold"] = 0.3
        _, low = run_comparison(out_dir=tmp_path)
        p.router["confidence_threshold"] = 0.95
        _, high = run_comparison(out_dir=tmp_path)
    finally:
        p.router["confidence_threshold"] = original
    assert low["threshold"] == 0.3 and high["threshold"] == 0.95
    assert low["router_share_on_slm"] >= high["router_share_on_slm"]

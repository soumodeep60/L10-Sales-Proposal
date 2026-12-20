"""Day 2 lab: SLM vs LLM on your project's 20 labelled questions (Demo 3).

Run from agent-service/:   python -m app.compare
Writes reports/day2_comparison.csv (one row per question) and reports/day2_summary.json.
Use the numbers in docs/decision_note.md and to set router.confidence_threshold in project.yaml.
"""
import csv
import json

from . import config
from .llm import LLMClient
from .project import load_project
from .router import route

COLUMNS = ["id", "question", "difficulty", "expected_label",
           "slm_label", "slm_confidence", "slm_correct", "slm_latency_ms", "slm_tokens", "slm_cost_usd",
           "llm_label", "llm_correct", "llm_latency_ms", "llm_tokens", "llm_cost_usd",
           "router_label", "router_model", "router_correct", "router_cost_usd"]


def run_comparison(project_id=None, out_dir=None):
    project = load_project(project_id)
    slm, llm = LLMClient("slm"), LLMClient("llm")
    rows = []
    for q in project.questions:
        s = slm.classify(q["question"], project.labels, q["label"])
        l = llm.classify(q["question"], project.labels, q["label"])
        r = route(q["question"], project, slm, llm, q["label"])
        sr, lr = s["result"], l["result"]
        rows.append({
            "id": q["id"], "question": q["question"], "difficulty": q.get("difficulty", "easy"),
            "expected_label": q["label"],
            "slm_label": s["label"], "slm_confidence": s["confidence"], "slm_correct": int(s["label"] == q["label"]),
            "slm_latency_ms": sr.latency_ms, "slm_tokens": sr.tokens_in + sr.tokens_out, "slm_cost_usd": sr.cost_usd,
            "llm_label": l["label"], "llm_correct": int(l["label"] == q["label"]),
            "llm_latency_ms": lr.latency_ms, "llm_tokens": lr.tokens_in + lr.tokens_out, "llm_cost_usd": lr.cost_usd,
            "router_label": r["label"], "router_model": r["model_used"], "router_correct": int(r["label"] == q["label"]),
            "router_cost_usd": round(sum(c["cost_usd"] for c in r["calls"]), 6),
        })
    out = out_dir or config.REPORTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "day2_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    n = len(rows) or 1
    summary = {
        "project": project.id, "mode": config.MODE, "questions": len(rows),
        "threshold": project.router["confidence_threshold"],
        "slm_accuracy": round(sum(r["slm_correct"] for r in rows) / n, 2),
        "llm_accuracy": round(sum(r["llm_correct"] for r in rows) / n, 2),
        "router_accuracy": round(sum(r["router_correct"] for r in rows) / n, 2),
        "router_share_on_slm": round(sum(r["router_model"] == "slm" for r in rows) / n, 2),
        "avg_latency_ms": {"slm": round(sum(r["slm_latency_ms"] for r in rows) / n, 1),
                           "llm": round(sum(r["llm_latency_ms"] for r in rows) / n, 1)},
        "total_cost_usd": {"slm": round(sum(r["slm_cost_usd"] for r in rows), 6),
                           "llm": round(sum(r["llm_cost_usd"] for r in rows), 6),
                           "router": round(sum(r["router_cost_usd"] for r in rows), 6)},
    }
    (out / "day2_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return rows, summary


if __name__ == "__main__":
    _, s = run_comparison()
    print(json.dumps(s, indent=2))
    if s["mode"] == "mock":
        print("\nMock mode: latency and cost are simulated and the LLM uses the labelled answer. "
              "Set MODE=live in .env for real numbers.")

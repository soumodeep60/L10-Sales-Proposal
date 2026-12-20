"""LCEL multi-chain (Day 2, Demo 5): classify -> retrieve -> answer.

Each step is a LangChain Runnable joined with `|`, like a pipeline of Express middleware.
Each step adds a record to state["steps"]; the trace and the React stream show those records.
On Day 3 this chain is replaced by a LangGraph agent with tools, behind the same POST /runs.
"""
import time

from langchain_core.runnables import RunnableLambda

from .llm import LLMClient
from .project import Project
from .router import route


def _step(state, name, started, output, calls):
    tokens = sum(c["tokens_in"] + c["tokens_out"] for c in calls)
    cost = sum(c["cost_usd"] for c in calls)
    model_latency = sum(c["latency_ms"] for c in calls)
    state["steps"].append({
        "name": name, "output": output, "tokens": tokens, "cost_usd": round(cost, 6),
        "latency_ms": round(model_latency or (time.perf_counter() - started) * 1000, 1),
        "models": [c["model"] for c in calls],
    })
    return state


def retrieve(question: str, kb: list, k: int = 2) -> list:
    """Keyword-overlap retrieval over projects/<id>/kb.jsonl. Real RAG over documents comes on Day 3."""
    words = {w.strip("?,.!").lower() for w in question.split() if len(w) > 3}
    scored = []
    for doc in kb:
        text = (doc["title"] + " " + doc["text"]).lower()
        scored.append((sum(1 for w in words if w in text), doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for s, d in scored[:k] if s > 0] or [d for _, d in scored[:1]]


def build_chain(project: Project, slm: LLMClient, llm: LLMClient):
    def classify(state):
        t = time.perf_counter()
        decision = route(state["question"], project, slm, llm, state.get("expected"))
        state["route"] = {k: v for k, v in decision.items() if k != "calls"}
        return _step(state, "classify", t, state["route"], decision["calls"])

    def fetch(state):
        t = time.perf_counter()
        docs = retrieve(state["question"], project.kb)
        state["context"] = docs
        return _step(state, "retrieve", t, {"doc_ids": [d["id"] for d in docs]}, [])

    def answer(state):
        t = time.perf_counter()
        model = slm if state["route"]["model_used"] == "slm" else llm
        context = "\n".join(f"[{d['title']}]: {d['text']}" for d in state["context"])
        messages = [
            {"role": "system", "content": f"You help the {project.name}. Answer only from the context. "
                                          "If the context does not cover it, say so."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {state['question']}"},
        ]
        res = model.chat(messages, temperature=state.get("temperature", 0.2), max_tokens=200)
        state["answer"] = res.text
        state["answer_model"] = res.model
        return _step(state, "answer", t, {"answer": res.text, "model": res.model}, [res.to_dict()])

    return RunnableLambda(classify) | RunnableLambda(fetch) | RunnableLambda(answer)


def run_chain(question: str, project: Project, slm: LLMClient, llm: LLMClient, **extra) -> dict:
    state = {"question": question, "steps": [], **extra}
    return build_chain(project, slm, llm).invoke(state)

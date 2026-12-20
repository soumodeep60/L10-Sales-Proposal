"""SLM router with LLM fallback (Day 2, Demo 4).

The SLM labels the request first because it is cheap and fast. If it is not confident enough,
the request goes to the LLM. The threshold lives in your project.yaml (router.confidence_threshold).
"""
from .llm import LLMClient
from .project import Project


def route(question: str, project: Project, slm: LLMClient, llm: LLMClient, expected: str = None) -> dict:
    threshold = float(project.router["confidence_threshold"])
    first = slm.classify(question, project.labels, expected)
    steps = [first["result"]]
    if first["confidence"] >= threshold and first["label"] != "other":
        decision = {"label": first["label"], "confidence": first["confidence"], "model_used": "slm",
                    "reason": f"SLM confidence {first['confidence']:.2f} >= threshold {threshold:.2f}"}
    else:
        second = llm.classify(question, project.labels, expected)
        steps.append(second["result"])
        why = "label 'other'" if first["label"] == "other" else f"confidence {first['confidence']:.2f} < {threshold:.2f}"
        decision = {"label": second["label"], "confidence": second["confidence"], "model_used": "llm",
                    "reason": f"Fell back to LLM: SLM {why}"}
    decision["slm_label"] = first["label"]
    decision["slm_confidence"] = first["confidence"]
    decision["calls"] = [r.to_dict() for r in steps]
    return decision

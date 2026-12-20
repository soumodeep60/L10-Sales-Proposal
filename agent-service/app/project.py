"""Loads your project pack from projects/<id>/: project.yaml, questions.jsonl and kb.jsonl."""
import json
from dataclasses import dataclass, field
from functools import lru_cache

import yaml

from . import config


@dataclass
class Project:
    id: str
    name: str
    summary: str
    roles: dict
    labels: dict                    # label -> list of keywords (used by the mock SLM)
    risky_action: str
    router: dict
    pii_fields: list
    limits: dict
    eval: dict
    tools: list
    commercial_guardrails: dict = field(default_factory=dict)
    questions: list = field(default_factory=list)   # 20 labelled questions for the Day 2 comparison
    kb: list = field(default_factory=list)          # small knowledge base for the Day 2 chain

    @property
    def label_names(self):
        return list(self.labels.keys())


def _read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_project(project_id: str = None) -> Project:
    """Same object for the same project, however it is asked for, so an in-memory change is seen everywhere."""
    return _load(project_id or config.PROJECT)


@lru_cache(maxsize=16)
def _load(pid: str) -> Project:
    folder = config.PROJECTS_DIR / pid
    if not folder.exists():
        raise FileNotFoundError(f"Project '{pid}' not found in {config.PROJECTS_DIR}. Set PROJECT in .env.")
    data = yaml.safe_load((folder / "project.yaml").read_text(encoding="utf-8"))
    return Project(
        id=data["id"], name=data["name"], summary=data.get("summary", ""),
        roles=data["roles"], labels=data["labels"], risky_action=data["risky_action"],
        router=data["router"], pii_fields=data.get("pii_fields", []), limits=data.get("limits", {}),
        eval=data.get("eval", {}), tools=data.get("tools", []),
        commercial_guardrails=data.get("commercial_guardrails", {}),
        questions=_read_jsonl(folder / "questions.jsonl"), kb=_read_jsonl(folder / "kb.jsonl"),
    )

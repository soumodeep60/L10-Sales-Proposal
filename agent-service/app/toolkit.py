"""Day 3 · helpers every project's tools.py uses: errors as data, knowledge-base search, idempotent writes.

JS view: think of this as a small utils module your route handlers import.
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from . import config

DATA_DIR = config.ROOT / "agent-service" / ".data"      # never committed (see .gitignore)
ACTIONS_FILE = DATA_DIR / "actions.jsonl"                # stands in for the real system the risky tool writes to

ACTION_WORDS = ["raise", "create", "open", "flag", "escalate", "mark", "change", "resize", "stop", "send",
                "decide", "approve", "pay", "submit", "book", "publish", "reset", "grant", "activate",
                "onboard", "ticket", "exception", "task"]   # CHANGE: words in a question that mean "do something"


def ok(**data) -> str:
    return json.dumps({"ok": True, **data})


def error(code: str, message: str) -> str:
    """Tools return errors as data. The model reads them and can retry or explain; the run never crashes."""
    return json.dumps({"ok": False, "error": code, "message": message})


def _words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9-]+", text.lower()) if len(w) > 2}


def search_kb(kb: list, query: str, top_k: int = 3) -> list:
    """Keyword overlap search over projects/<id>/kb.jsonl. Swap for embeddings in live mode if you like."""
    q = _words(query)
    scored = [(len(q & _words(d["title"] + " " + d["text"])), d) for d in kb]
    hits = [d for score, d in sorted(scored, key=lambda x: -x[0]) if score > 0][:top_k]
    return hits or kb[:1]


def wants_action(text: str, risky_action: str = "") -> bool:
    words = _words(text)
    verbs = set(ACTION_WORDS) | set(risky_action.split("_")[:1])
    return bool(words & verbs)


def strip_pii(record: dict, pii_fields: list) -> dict:
    """Never hand PII to the model: drop fields listed in project.yaml pii_fields."""
    return {k: v for k, v in record.items() if k not in set(pii_fields)}


def record_action(action: str, target: str, reason: str, details: dict | None = None) -> dict:
    """Idempotent write: the same action + target + reason always returns the same id, and is stored once."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(f"{action}|{target.strip().lower()}|{reason.strip().lower()}".encode()).hexdigest()[:10]
    existing = []
    if ACTIONS_FILE.exists():
        existing = [json.loads(line) for line in ACTIONS_FILE.read_text(encoding="utf-8").splitlines() if line]
    for row in existing:
        if row["key"] == key:
            return {"action_id": row["action_id"], "duplicate": True}
    prefix = "".join(p[0] for p in action.split("_")).upper()
    row = {"key": key, "action_id": f"{prefix}-{len(existing) + 1:04d}", "action": action, "target": target,
           "reason": reason, "details": details or {}, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    with ACTIONS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return {"action_id": row["action_id"], "duplicate": False}

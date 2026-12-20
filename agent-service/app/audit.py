"""Day 3 · append-only audit log for the agent: every model call, tool call and approval decision.

Express keeps its own audit (api/src/audit.js) for logins and approve attempts. Both carry run_id.
See one run:   python -m app.audit --run <run_id>
"""
import argparse
import json
from datetime import datetime, timezone

from .toolkit import DATA_DIR

AUDIT_FILE = DATA_DIR / "audit.jsonl"


def write(state: dict, event: str, **details) -> dict:
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "run_id": state.get("run_id", "-"),
           "event": event, "user_id": state.get("user_id", "?"), "role": state.get("role", "?"), **details}
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with AUDIT_FILE.open("a", encoding="utf-8") as f:   # insert only: rows are never updated or deleted
        f.write(json.dumps(row, default=str) + "\n")
    return row


def read(run_id: str | None = None) -> list:
    if not AUDIT_FILE.exists():
        return []
    rows = [json.loads(line) for line in AUDIT_FILE.read_text(encoding="utf-8").splitlines() if line]
    return [r for r in rows if run_id is None or r.get("run_id") == run_id]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", help="run id to show (default: all)")
    a = ap.parse_args()
    rows = read(a.run)
    print(f"{len(rows)} audit rows" + (f" for {a.run}" if a.run else ""))
    for r in rows:
        extra = {k: v for k, v in r.items() if k not in ("at", "run_id", "event", "user_id", "role")}
        print(f"{r['at']}  {r['run_id']:<16} {r['event']:<20} {r['user_id']:<10} {r['role']:<8} {json.dumps(extra)}")

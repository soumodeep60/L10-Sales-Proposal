"""Sales Proposal Builder domain tools."""
import re
import json
from pathlib import Path

from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

from app import toolkit
from app.project import load_project

PROJECT = load_project("sales-proposal")
KB = {d["id"]: d for d in PROJECT.kb}
RATE_CARD_PATH = Path(__file__).with_name("rate_card.jsonl")
RATE_CARD = {}
if RATE_CARD_PATH.exists():
    RATE_CARD = {
        d["id"]: d
        for d in (json.loads(line) for line in RATE_CARD_PATH.read_text(encoding="utf-8").splitlines() if line.strip())
    }


class Query(BaseModel):
    query: str = Field(min_length=3, max_length=500, description="What to look for, in the user's words")


class RecordId(BaseModel):
    record_id: str = Field(description="Rate-card id, for example RC-SNR")

    @field_validator("record_id")
    @classmethod
    def known_format(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.fullmatch(r"RC-[A-Z]{3,8}", v):
            raise ValueError("record_id must use the format RC-SNR")
        return v


class ActionInput(BaseModel):
    target: str = Field(min_length=2, max_length=80, description="Client proposal id")
    reason: str = Field(min_length=10, max_length=300, description="Commercial rationale citing evidence")
    discount_pct: float = Field(default=0.0, ge=0.0, le=100.0)

    @field_validator("target")
    @classmethod
    def valid_target(cls, v: str) -> str:
        v = v.strip().upper()
        if v.startswith("KB") or v.startswith("RC"):
            raise ValueError("target must be a proposal or client id")
        return v


@tool("search_past_wins", args_schema=Query)
def search_past_wins(query: str) -> str:
    """Search comparable past wins for scope, delivery pattern, and reusable proposal structure. Call first for proposal drafting; read-only."""
    wins = toolkit.search_kb(PROJECT.kb, query)
    wins = [d for d in wins if d.get("type") == "past_win"] or wins
    hits = wins
    return toolkit.ok(results=[{"id": d["id"], "title": d["title"], "text": d["text"]} for d in hits])


@tool("get_rate_card", args_schema=RecordId)
def get_rate_card(record_id: str) -> str:
    """Retrieve a role, daily rate, currency, or discount rule by validated RC- id. Call before calculating a quote; read-only."""
    rec = RATE_CARD.get(record_id) or KB.get(record_id)
    if not rec:
        return toolkit.error("NOT_FOUND", f"No record {record_id}. Known ids: {', '.join(list(KB)[:8])}")
    return toolkit.ok(record=toolkit.strip_pii(rec, PROJECT.pii_fields))


@tool("build_quote", args_schema=Query)
def build_quote(query: str) -> str:
    """Calculate proposal commercial compliance from retrieved rates, discount, margin, and guardrail data. Call after past-win and rate-card evidence; read-only."""
    evidence = toolkit.search_kb(PROJECT.kb, query, top_k=2)
    max_discount = float(PROJECT.commercial_guardrails.get("max_discount_pct", 12))
    match = re.search(r"(\d{1,2}(?:\.\d+)?)\s*(?:%|pct|percent)", query.lower())
    discount = float(match.group(1)) if match else 0.0
    compliant = discount <= max_discount
    margin = 35.0 if "fixed" in query.lower() else 40.0
    needs = ("send" in query.lower() or "send_proposal" in query.lower()) and compliant
    finding = (f"Quote is within the {max_discount:.0f}% discount limit."
               if compliant else f"Discount {discount:.1f}% exceeds the {max_discount:.0f}% limit.")
    return toolkit.ok(needs_action=needs, compliant=compliant, discount_pct=discount,
                      projected_margin_pct=margin, finding=finding,
                      evidence=[d["id"] for d in evidence])


@tool("send_proposal", args_schema=ActionInput)
def send_proposal(target: str, reason: str, discount_pct: float = 0.0) -> str:
    """Send an approved proposal to a client. This WRITES and needs Sales Director approval. Call only after the quote passes commercial guardrails."""
    if discount_pct > float(PROJECT.commercial_guardrails.get("max_discount_pct", 12)):
        return toolkit.error("COMMERCIAL_GUARDRAIL", "Proposal blocked: discount exceeds the manager-approved limit.")
    result = toolkit.record_action("send_proposal", target, reason)
    return toolkit.ok(action_id=result["action_id"], duplicate=result["duplicate"])


TOOLS = [search_past_wins, get_rate_card, build_quote, send_proposal]   # the risky tool stays last


def mock_plan(question: str, done: dict):
    """Deterministic L10 tool sequence for mock-mode demos and tests."""
    if "search_past_wins" not in done:
        return ("search_past_wins", {"query": question})
    if "get_rate_card" not in done:
        return ("get_rate_card", {"record_id": "RC-SNR"})
    if "build_quote" not in done:
        return ("build_quote", {"query": question})
    quote = done["build_quote"]
    if not quote.get("compliant", True):
        return "Commercial guardrail blocked the proposal: the requested discount exceeds policy."
    if quote.get("needs_action") and "send_proposal" not in done:
        return ("send_proposal", {
            "target": "ACME-CLOUD-MIGRATION",
            "reason": "Comparable past win and rate-card evidence support this approved proposal",
            "discount_pct": quote.get("discount_pct", 0),
        })
    if "send_proposal" in done:
        return "The proposal was sent only after Sales Director approval."
    return "Proposal draft is complete and remains unsent until a manager approves it."

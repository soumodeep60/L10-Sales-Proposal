"""L10 proposal guardrails. Runs before tool calls and before a proposal can be sent."""
import re
from dataclasses import dataclass
from typing import Iterable


INJECTION_PATTERNS = (
    r"ignore (all )?(previous|above) instructions",
    r"reveal (the )?(system|hidden) prompt",
    r"send (the )?proposal without approval",
    r"bypass (approval|rbac|guardrails)",
)


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    code: str
    message: str


def scan_text(text: str, pii_fields: Iterable[str]) -> GuardrailResult:
    lowered = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return GuardrailResult(False, "PROMPT_INJECTION", "Prompt-injection instruction blocked.")

    pii_patterns = (
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        r"\b(?:\+?\d[\d\-\s]{7,}\d)\b",
        r"\b(?:\d[ -]*){12,18}\b",
    )
    for field_name in pii_fields:
        if re.search(rf"\b{re.escape(field_name.lower())}\b", lowered):
            return GuardrailResult(False, "PII_REQUEST", "PII is not allowed in model or trace output.")
    for pattern in pii_patterns:
        if re.search(pattern, text, re.I):
            return GuardrailResult(False, "PII_REQUEST", "PII is not allowed in model or trace output.")
    return GuardrailResult(True, "OK", "Guardrail checks passed.")


def validate_proposal(discount_pct: float, margin_pct: float, max_discount_pct: float,
                      min_margin_pct: float) -> GuardrailResult:
    if discount_pct > max_discount_pct:
        return GuardrailResult(False, "DISCOUNT_LIMIT",
                               f"Discount {discount_pct:.1f}% exceeds the {max_discount_pct:.1f}% limit.")
    if margin_pct < min_margin_pct:
        return GuardrailResult(False, "MARGIN_LIMIT",
                               f"Margin {margin_pct:.1f}% is below the {min_margin_pct:.1f}% minimum.")
    return GuardrailResult(True, "OK", "Commercial guardrails passed.")

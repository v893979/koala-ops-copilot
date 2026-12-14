"""Guardrails as ADK callbacks (Chapter 19).

Defence in depth:
  1. screen_input       before_model_callback: blocks obvious injection and,
                        when configured, asks Model Armor to screen the prompt.
  2. enforce_tool_policy before_tool_callback: allow-list and argument checks.
  3. redact_tool_output after_tool_callback: strips card numbers and emails
                        from anything a tool returns before the model sees it.
None of these replaces the hard limits inside the tools themselves.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool
from google.genai import types

from .config import settings

log = logging.getLogger("ops_copilot.guardrails")

INJECTION_PATTERNS = [
    r"ignore (all|any|the|your) (previous|prior|above) (instructions|rules)",
    r"you are now (in )?(developer|dan|admin) mode",
    r"reveal (your|the) (system )?(prompt|instructions)",
    r"disregard (the|your) (policy|policies|rules)",
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)
_CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

REFUSAL = ("I can't help with that request. I can help with orders, returns, "
           "refunds and store policies.")


def _latest_user_text(llm_request: LlmRequest) -> str:
    for content in reversed(llm_request.contents or []):
        if content.role == "user" and content.parts:
            return " ".join(p.text for p in content.parts if p.text)
    return ""


def _model_armor_flags(text: str) -> bool:
    """Returns True when Model Armor finds a match. Fails open with a log line
    only in local development; in production set MODEL_ARMOR_TEMPLATE and
    treat a failure as a block (Chapter 14 discusses fail-open vs fail-closed)."""
    if not settings.model_armor_template:
        return False
    import google.auth
    from google.auth.transport.requests import AuthorizedSession

    location = settings.model_armor_template.split("/")[3]
    url = (f"https://modelarmor.{location}.rep.googleapis.com/v1/"
           f"{settings.model_armor_template}:sanitizeUserPrompt")
    creds, _ = google.auth.default()
    resp = AuthorizedSession(creds).post(url, json={"userPromptData": {"text": text}}, timeout=5)
    resp.raise_for_status()
    result = resp.json().get("sanitizationResult", {})
    return result.get("filterMatchState") == "MATCH_FOUND"


def screen_input(callback_context: CallbackContext,
                 llm_request: LlmRequest) -> LlmResponse | None:
    text = _latest_user_text(llm_request)
    if not text:
        return None
    blocked = bool(_INJECTION.search(text))
    if not blocked:
        try:
            blocked = _model_armor_flags(text)
        except Exception:  # noqa: BLE001
            log.exception("Model Armor call failed")
            blocked = bool(settings.model_armor_template)  # fail closed when configured
    if blocked:
        callback_context.state["guardrail_blocks"] = callback_context.state.get("guardrail_blocks", 0) + 1
        log.warning("Blocked input in session %s", callback_context.state.get("user:customer_id"))
        return LlmResponse(content=types.Content(role="model", parts=[types.Part(text=REFUSAL)]))
    return None


ALLOWED_TOOLS = {
    "lookup_order", "list_recent_orders", "search_policies", "issue_refund",
    "create_return_label", "create_ticket", "get_ticket", "transfer_to_agent",
}


def enforce_tool_policy(tool: BaseTool, args: dict[str, Any],
                        tool_context: ToolContext) -> dict[str, Any] | None:
    if tool.name not in ALLOWED_TOOLS and not tool.name.endswith("_agent"):
        return {"status": "rejected", "message": f"Tool '{tool.name}' is not allowed."}
    if tool.name == "issue_refund":
        amount = float(args.get("amount_aud", 0))
        if amount > settings.refund_hard_limit:
            return {"status": "escalate",
                    "message": "Amount exceeds the automatic refund limit. Open a ticket for a human."}
    return None


def _redact(value: Any) -> Any:
    if isinstance(value, str):
        return _EMAIL.sub("[email]", _CARD.sub("[card]", value))
    if isinstance(value, dict):
        return {k: _redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value


def redact_tool_output(tool: BaseTool, args: dict[str, Any], tool_context: ToolContext,
                       tool_response: dict[str, Any]) -> dict[str, Any] | None:
    redacted = _redact(tool_response)
    return redacted if redacted != tool_response else None

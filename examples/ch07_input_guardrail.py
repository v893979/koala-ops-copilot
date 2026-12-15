"""Chapter 7: a layered input guardrail."""

import re

INJECTION = re.compile(
    r"ignore (all |your |the )?(previous |prior )?instructions"
    r"|you are now|system prompt|developer mode", re.IGNORECASE)
MAX_CHARS = 4000


def screen(text: str, classifier=None) -> dict:
    """Return {"allow": bool, "reason": str}. Cheap checks run first."""
    if len(text) > MAX_CHARS:
        return {"allow": False, "reason": "input too long"}
    if INJECTION.search(text):
        return {"allow": False, "reason": "injection pattern"}
    if classifier is not None:        # e.g. Model Armor or an LLM check
        verdict = classifier(text)
        if verdict.get("unsafe"):
            return {"allow": False, "reason": verdict.get("category",
                                                         "unsafe")}
    return {"allow": True, "reason": "ok"}


def guarded(agent, classifier=None):
    """Wrap any agent function so blocked input never reaches it."""
    def run(text: str) -> str:
        decision = screen(text, classifier)
        if not decision["allow"]:
            return ("I can't help with that request. "
                    "I can help with orders, returns and refunds.")
        return agent(text)
    return run

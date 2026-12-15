"""Chapter 14: redact personal data before it is logged or stored."""

import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?61|0)[2-478](?:[ -]?\d){8}")  # Australia
CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")


def luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2)
                for i, d in enumerate(digits))
    return total % 10 == 0


def redact(text: str) -> tuple[str, dict]:
    counts = {"email": 0, "phone": 0, "card": 0}

    def sub(kind, label):
        def repl(match):
            if kind == "card" and not luhn_ok(match.group()):
                return match.group()     # an order number, not a card
            counts[kind] += 1
            return f"[{label}]"
        return repl

    text = CARD.sub(sub("card", "CARD"), text)
    text = EMAIL.sub(sub("email", "EMAIL"), text)
    text = PHONE.sub(sub("phone", "PHONE"), text)
    return text, counts


def assert_clean(text: str) -> None:
    """Fail loudly in tests or a pipeline if personal data slips out."""
    _, counts = redact(text)
    leaked = {k: v for k, v in counts.items() if v}
    if leaked:
        raise ValueError(f"personal data found: {leaked}")

"""Policy search (Chapter 17).

Two interchangeable backends:

* ``local``: a tiny keyword ranker over the markdown files in data/policies.
  It needs no cloud resources and is good enough to learn the RAG workflow.
* ``rag_engine``: the managed RAG Engine on Gemini Enterprise Agent Platform,
  through ADK's built-in retrieval tool.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache
from typing import Any

from ..config import DATA_DIR, settings

_WORD = re.compile(r"[a-z0-9]+")
_STOP = set("a an and are as at be by for from has have how i in is it of on or "
            "the to was what when where which who will with my can do does".split())


def _tokens(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in _STOP]


@lru_cache(maxsize=1)
def _chunks() -> list[dict[str, Any]]:
    """Splits each policy file into sections at its level-2 headings."""
    chunks = []
    for path in sorted((DATA_DIR / "policies").glob("*.md")):
        title = path.stem.replace("_", " ").title()
        for section in re.split(r"\n(?=## )", path.read_text(encoding="utf-8")):
            text = section.strip()
            if text:
                chunks.append({"source": f"{path.name}", "title": title,
                               "text": text, "tokens": Counter(_tokens(text))})
    return chunks


def search_policies(query: str) -> dict[str, Any]:
    """Searches Koala Outfitters' customer policies (returns, refunds,
    shipping, warranty) and returns the most relevant passages with sources.

    Args:
        query: A natural-language question, for example "refund window for
            sale items".
    """
    chunks = _chunks()
    q = _tokens(query)
    if not q:
        return {"status": "error", "message": "Empty query."}
    n = len(chunks)
    df = Counter(t for c in chunks for t in set(c["tokens"]))
    scored = []
    for c in chunks:
        score = sum(
            c["tokens"][t] * math.log(1 + n / (1 + df[t])) for t in q if t in c["tokens"]
        )
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda s: s[0], reverse=True)
    passages = [{"source": c["source"], "text": c["text"]} for _, c in scored[:3]]
    return {"status": "found" if passages else "not_found", "passages": passages}


def policy_tool():
    """Returns the policy tool for the configured backend."""
    if settings.policy_backend == "rag_engine" and settings.rag_corpus:
        from google.adk.tools.retrieval.vertex_ai_rag_retrieval import (
            VertexAiRagRetrieval,
        )

        return VertexAiRagRetrieval(
            name="search_policies",
            description=search_policies.__doc__.split("\n\n")[0],
            rag_corpora=[settings.rag_corpus],
            similarity_top_k=4,
        )
    return search_policies

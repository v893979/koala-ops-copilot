"""Chapter 5: RAG from scratch over the capstone's policy files."""

import os
import pathlib
import re

import numpy as np

POLICIES = pathlib.Path(__file__).parent.parent / "data" / "policies"


def chunk_by_heading(folder=POLICIES) -> list[dict]:
    chunks = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for part in re.split(r"\n(?=## )", text):
            if part.strip():
                chunks.append({"source": path.name, "text": part.strip()})
    return chunks


def gemini_embed(texts: list[str]) -> np.ndarray:
    from google import genai
    client = genai.Client()
    result = client.models.embed_content(
        model=os.environ["EMBED_MODEL"], contents=texts)
    return np.array([e.values for e in result.embeddings])


class VectorIndex:
    def __init__(self, chunks: list[dict], embed=gemini_embed):
        self.chunks, self.embed = chunks, embed
        vectors = embed([c["text"] for c in chunks])
        self.vectors = vectors / np.linalg.norm(vectors, axis=1,
                                                keepdims=True)

    def search(self, query: str, k: int = 3) -> list[dict]:
        q = self.embed([query])[0]
        scores = self.vectors @ (q / np.linalg.norm(q))  # cosine
        best = np.argsort(-scores)[:k]
        return [self.chunks[i] | {"score": float(scores[i])}
                for i in best]


def answer(question: str, index: VectorIndex, model) -> dict:
    hits = index.search(question)
    context = "\n\n".join(f"[{i + 1}] ({h['source']}) {h['text']}"
                          for i, h in enumerate(hits))
    prompt = (f"Answer only from the numbered passages and cite them "
              f"like [1]. If they do not answer it, say so.\n\n"
              f"{context}\n\nQuestion: {question}\n"
              'Reply as JSON: {"answer": "...", "citations": [1]}')
    return model(prompt) | {"sources": [h["source"] for h in hits]}

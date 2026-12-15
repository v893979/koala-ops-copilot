"""Chapter 5: hybrid search (BM25 + vectors), fusion and re-ranking."""

import math
import re
from collections import Counter

WORD = re.compile(r"[a-z0-9-]+")


def tokens(text: str) -> list[str]:
    return WORD.findall(text.lower())


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.docs = [Counter(tokens(d)) for d in docs]
        self.k1, self.b = k1, b
        self.avg = sum(sum(d.values()) for d in self.docs) / len(docs)
        df = Counter(t for d in self.docs for t in d)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5))
                    for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        out = []
        for d in self.docs:
            length, s = sum(d.values()), 0.0
            for t in tokens(query):
                tf = d.get(t, 0)
                s += self.idf.get(t, 0) * tf * (self.k1 + 1) / (
                    tf + self.k1 * (1 - self.b + self.b * length / self.avg))
            out.append(s)
        return out


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal rank fusion: merge ranked lists of document ids."""
    fused = Counter()
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            fused[doc_id] += 1 / (k + rank)
    return [doc_id for doc_id, _ in fused.most_common()]


def rerank(query: str, docs: list[str], candidates: list[int],
           judge, keep: int = 3) -> list[int]:
    """Re-score the fused candidates with a slower, better model."""
    scored = [(judge(query, docs[i]), i) for i in candidates]
    return [i for _, i in sorted(scored, reverse=True)[:keep]]


def hybrid_search(query, docs, vector_ranking, judge, top=20):
    bm25 = BM25(docs).scores(query)
    keyword_ranking = sorted(range(len(docs)), key=lambda i: -bm25[i])
    fused = rrf([keyword_ranking[:top], vector_ranking[:top]])
    return rerank(query, docs, fused[:top], judge)

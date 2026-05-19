from __future__ import annotations

import re
from collections import Counter

from src.models import EvidenceChunk, VariantCase


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9*_.>-]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def lexical_score(query: str, document: str) -> float:
    query_terms = Counter(tokenize(query))
    document_terms = Counter(tokenize(document))
    if not query_terms:
        return 0.0
    overlap = sum(min(count, document_terms.get(term, 0)) for term, count in query_terms.items())
    return round(overlap / sum(query_terms.values()), 3)


def retrieve_evidence(
    variant_case: VariantCase,
    chunks: list[EvidenceChunk],
    top_k: int = 8,
) -> list[EvidenceChunk]:
    scored_chunks = [
        chunk.model_copy(update={"relevance_score": lexical_score(variant_case.query_text, chunk.searchable_text)})
        for chunk in chunks
    ]
    scored_chunks.sort(key=lambda chunk: (chunk.relevance_score, chunk.gene == variant_case.gene), reverse=True)
    return scored_chunks[:top_k]


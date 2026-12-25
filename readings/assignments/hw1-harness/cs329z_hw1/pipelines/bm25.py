"""BM25 retrieval over an in-memory inverted index."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import heapq
import math

from cs329z_hw1.tokenizer import tokenize


K1 = 1.5
B = 0.75


@dataclass(frozen=True)
class BM25Index:
    """The corpus statistics required to score only matching documents."""

    postings: dict[str, tuple[tuple[int, int], ...]]
    doc_lengths: tuple[int, ...]
    document_count: int
    average_length: float


def build_index(docs: list[str]) -> BM25Index:
    """Build an inverted index in one pass over ``docs``."""

    postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    doc_lengths: list[int] = []
    total_length = 0

    for doc_id, text in enumerate(docs):
        tokens = tokenize(text)
        length = len(tokens)
        doc_lengths.append(length)
        total_length += length

        # Each posting stores the term frequency needed by BM25. Counter also
        # ensures one posting per term and document.
        for term, frequency in Counter(tokens).items():
            postings[term].append((doc_id, frequency))

    document_count = len(docs)
    average_length = total_length / document_count if document_count else 0.0
    return BM25Index(
        postings={term: tuple(entries) for term, entries in postings.items()},
        doc_lengths=tuple(doc_lengths),
        document_count=document_count,
        average_length=average_length,
    )


def search(index: BM25Index, query: str, k: int) -> list[tuple[int, float]]:
    """Return the top BM25 matches without scanning the whole corpus."""

    if k <= 0 or index.document_count == 0:
        return []

    # BM25 in this assignment treats repeated query terms as one term.
    query_terms = set(tokenize(query))
    if not query_terms:
        return []

    scores: dict[int, float] = defaultdict(float)
    lengths = index.doc_lengths
    document_count = index.document_count
    average_length = index.average_length

    for term in query_terms:
        term_postings = index.postings.get(term)
        if not term_postings:
            continue

        document_frequency = len(term_postings)
        inverse_document_frequency = math.log(
            (document_count - document_frequency + 0.5)
            / (document_frequency + 0.5)
            + 1.0
        )

        for doc_id, term_frequency in term_postings:
            length_normalization = K1 * (
                1.0 - B + B * lengths[doc_id] / average_length
            )
            scores[doc_id] += (
                inverse_document_frequency
                * term_frequency
                * (K1 + 1.0)
                / (term_frequency + length_normalization)
            )

    if not scores:
        return []

    ranking_key = lambda item: (-item[1], item[0])
    if len(scores) <= k:
        ranked = sorted(scores.items(), key=ranking_key)
    else:
        ranked = heapq.nsmallest(k, scores.items(), key=ranking_key)
    return [(int(doc_id), float(score)) for doc_id, score in ranked]

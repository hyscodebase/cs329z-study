"""Run BM25, toy concept retrieval, rank fusion, and retrieval metrics offline."""

import argparse
import math
import re
from collections import Counter

DOCUMENTS = {
    "aid-guide": "AQ42 student financial aid tuition waiver",
    "fee-faq": "annual parking fee and purchase information",
    "library": "library seats reservation and parking",
    "grant-guide": "bursary grant application deadline student",
    "campus-guide": "campus event grant application deadline",
    "aid-june": "AQ42 form due June financial aid",
}
CONCEPTS = {
    "help": "support",
    "subsidy": "support",
    "bursary": "support",
    "grant": "support",
    "aid": "support",
    "charge": "cost",
    "tuition": "cost",
    "fee": "cost",
}

EXAMPLES = [
    ("student subsidy", {"aid-guide", "grant-guide"}),
    ("AQ42 financial aid", {"aid-guide", "aid-june"}),
]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.casefold())


def rank_scores(scores: dict[str, float]) -> list[str]:
    return sorted(
        (key for key, score in scores.items() if score > 0),
        key=lambda key: (-scores[key], key),
    )


def rank_bm25(query: str, documents: dict[str, str], k1: float = 1.2, b: float = 0.75) -> list[str]:
    terms = sorted(set(tokenize(query)))
    token_counts = {key: Counter(tokenize(text)) for key, text in documents.items()}
    lengths = {key: counts.total() for key, counts in token_counts.items()}
    total_length = sum(lengths.values())
    if not terms or not total_length:
        return []
    average_length = total_length / len(lengths)
    document_frequencies = {
        term: sum(1 for counts in token_counts.values() if counts[term])
        for term in terms
    }

    scores = {}
    for key, counts in token_counts.items():
        score = 0.0
        length_adjustment = 1 - b + b * lengths[key] / average_length
        for term in terms:
            frequency = counts[term]
            if not frequency:
                continue
            document_frequency = document_frequencies[term]
            inverse_frequency = math.log1p(
                (len(documents) - document_frequency + 0.5) / (document_frequency + 0.5)
            )
            score += inverse_frequency * frequency * (k1 + 1) / (frequency + k1 * length_adjustment)
        scores[key] = score
    return rank_scores(scores)


def rank_concepts(query: str, documents: dict[str, str]) -> list[str]:
    def concepts(text: str) -> set[str]:
        return {CONCEPTS[token] for token in tokenize(text) if token in CONCEPTS}

    targets = concepts(query)
    scores = {}
    for key, text in documents.items():
        found = concepts(text)
        union = targets | found
        scores[key] = len(targets & found) / len(union) if union else 0
    return rank_scores(scores)


def fuse_rrf(ranks: list[list[str]], rank_constant: int = 60) -> list[str]:
    scores: dict[str, float] = {}
    for ranked in ranks:
        for rank, key in enumerate(ranked, start=1):
            scores[key] = scores.get(key, 0.0) + 1 / (rank_constant + rank)
    return rank_scores(scores)


def retrieval_metrics(ranked: list[str], relevant: set[str], k: int) -> dict[str, float]:
    if not relevant or k < 1:
        raise ValueError("retrieval metrics require at least one relevant document and k >= 1")
    top = ranked[:k]
    hits = set(top) & relevant
    first_hit = next((rank for rank, key in enumerate(top, start=1) if key in relevant), None)
    return {
        "hit": float(bool(hits)),
        "recall": len(hits) / len(relevant),
        "reciprocal_rank": 1 / first_hit if first_hit else 0.0,
    }


def check() -> None:
    assert rank_bm25("AQ42", DOCUMENTS)[:2] == ["aid-guide", "aid-june"]
    assert rank_bm25("subsidy", DOCUMENTS) == []
    assert rank_bm25("test", {}) == []
    assert rank_bm25("test", {"empty": ""}) == []
    assert rank_bm25("test", {"empty": "", "example": "test"}, b=1) == ["example"]
    assert "grant-guide" in rank_concepts("subsidy", DOCUMENTS)
    assert fuse_rrf([["b", "a"], ["a", "c"]])[0] == "a"
    assert retrieval_metrics(["A", "B", "C"], {"B", "D"}, 3) == {
        "hit": 1.0,
        "recall": 0.5,
        "reciprocal_rank": 0.5,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--k", type=int, default=3)
    args = parser.parse_args()
    if args.k < 1:
        parser.error("--k must be positive")
    if args.check:
        check()
        print("week 03 checks passed")
        return

    for query, relevant in EXAMPLES:
        print(f"query: {query} | relevant labels: {sorted(relevant)}")
        lexical = rank_bm25(query, DOCUMENTS)
        semantic = rank_concepts(query, DOCUMENTS)
        for name, rank in (
            ("BM25", lexical),
            ("concepts", semantic),
            ("RRF", fuse_rrf([lexical, semantic])),
        ):
            print(f"  {name:<8} {str(rank[:args.k]):<44} {retrieval_metrics(rank, relevant, args.k)}")


if __name__ == "__main__":
    main()

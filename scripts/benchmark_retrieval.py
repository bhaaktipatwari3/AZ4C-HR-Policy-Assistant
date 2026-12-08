"""Reproduce the small retrieval comparison described in RESEARCH.md.

Run after generating your own data:
    python scripts/benchmark_retrieval.py

This is an exploratory comparison on the generated sample questions, not a
held-out accuracy estimate and not a substitute for the evaluator's hidden tests.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant.qa import load_handbook, normalize_words, retrieve_section, split_sections

SAMPLES = ROOT / "data" / "sample_qa.json"


def tfidf_best(question: str, sections: list[dict]) -> dict | None:
    documents = [
        Counter(normalize_words(section["title"] + " " + section["content"]))
        for section in sections
    ]
    document_frequency = Counter(word for doc in documents for word in doc)
    count = len(documents)
    idf = {
        word: math.log((count + 1) / (frequency + 1)) + 1
        for word, frequency in document_frequency.items()
    }

    def vector(counts: Counter) -> dict[str, float]:
        return {
            word: (1 + math.log(freq)) * idf.get(word, 0.0)
            for word, freq in counts.items()
        }

    vectors = [vector(doc) for doc in documents]
    norms = [math.sqrt(sum(value * value for value in vec.values())) for vec in vectors]
    query = vector(Counter(normalize_words(question)))
    query_norm = math.sqrt(sum(value * value for value in query.values()))
    if not query_norm:
        return None

    similarities = []
    for section, doc_vector, doc_norm in zip(sections, vectors, norms):
        dot = sum(value * doc_vector.get(word, 0.0) for word, value in query.items())
        similarities.append(dot / (query_norm * doc_norm) if doc_norm else 0.0)
    return sections[max(range(len(sections)), key=similarities.__getitem__)]


MANUAL_QUESTIONS = [
    ("How many days are in the standard working week?", "2.1"),
    ("How do I record attendance when working remotely?", "2.2"),
    ("What happens if I arrive late repeatedly?", "2.3"),
    ("How soon must I use compensatory off?", "2.4"),
    ("What allowance is paid for night shifts?", "2.5"),
    ("When does the leave year start and end?", "3.1"),
    ("How early should I apply for planned leave?", "3.2"),
    ("What is the annual casual leave entitlement?", "4.1"),
    ("How much earned leave can be carried forward?", "4.2"),
    ("How many sick leave days are available?", "4.3"),
    ("What is the work from home weekly limit?", "5.1"),
    ("Do employees receive a home internet allowance?", "5.3"),
    ("What are the domestic hotel travel limits?", "6.2"),
    ("How do I submit expense claims?", "7.1"),
    ("What is the notice period when resigning?", "8.1"),
    ("What laptop memory is provided?", "9.1"),
    ("How many public holidays are listed for 2026?", "10.1"),
    ("What health insurance coverage is provided?", "11.1"),
    ("How long is the probation period?", "13.1"),
    ("How do I raise a workplace grievance?", "16.1"),
]


def evaluate(rows: list[tuple[str, str]], sections: list[dict]) -> tuple[int, int]:
    keyword_hits = 0
    tfidf_hits = 0
    for question, expected in rows:
        keyword_result = retrieve_section(question, sections)
        tfidf_result = tfidf_best(question, sections)
        keyword_hits += bool(keyword_result and keyword_result["number"] == expected)
        tfidf_hits += bool(tfidf_result and tfidf_result["number"] == expected)
    return keyword_hits, tfidf_hits


def main() -> None:
    if not SAMPLES.exists():
        raise SystemExit("Generate your handbook first: python data/generate.py --me <invitation email>")

    samples = json.loads(SAMPLES.read_text(encoding="utf-8"))
    sections = split_sections(load_handbook())
    supported_samples = [
        (item["question"], item["section"])
        for item in samples if item.get("section") is not None
    ]

    for label, rows in (
        ("Generated sample questions", supported_samples),
        ("Manually written questions", MANUAL_QUESTIONS),
    ):
        keyword_hits, tfidf_hits = evaluate(rows, sections)
        total = len(rows)
        print(f"{label}: {total} questions")
        print(f"  Keyword retrieval: {keyword_hits}/{total} ({keyword_hits / total:.1%})")
        print(f"  TF-IDF cosine:     {tfidf_hits}/{total} ({tfidf_hits / total:.1%})")

    print("Note: these are small local evaluations, not independent hidden-test results.")


if __name__ == "__main__":
    main()

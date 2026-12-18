"""Search hotel policy passages using keyword overlap or TF-IDF cosine similarity."""

import argparse
from collections import Counter
import json
from math import log, sqrt
from pathlib import Path
import re

DATA = Path(__file__).resolve().parent / "data"
METHODS = ("keyword", "tfidf")
STOP_WORDS = set("a an the i my we our can could do does did you your to of for at on in is are it be and or if with how what when where".split())


def load_data(filename):
    return json.loads((DATA / filename).read_text(encoding="utf-8"))


def tokenize(text):
    return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP_WORDS]


def normalize(vector):
    length = sqrt(sum(weight ** 2 for weight in vector.values()))
    return {term: weight / length for term, weight in vector.items()} if length else {}


class PolicySearch:
    def __init__(self, policies):
        self.policies = policies
        self.term_counts = [
            Counter(tokenize(f"{policy['title']} {policy['text']}")) for policy in policies
        ]
        frequencies = Counter(term for counts in self.term_counts for term in counts)
        self.idf = {
            term: log((1 + len(policies)) / (1 + frequency)) + 1
            for term, frequency in frequencies.items()
        }
        self.vectors = [self.vectorize(counts) for counts in self.term_counts]

    def vectorize(self, counts):
        return normalize({
            term: count * self.idf[term] for term, count in counts.items() if term in self.idf
        })

    def search(self, hotel, question, method="tfidf", limit=3):
        query_terms = Counter(tokenize(question))
        query_vector = self.vectorize(query_terms)
        results = []
        for policy, terms, vector in zip(self.policies, self.term_counts, self.vectors):
            if policy["hotel"] != hotel:
                continue
            if method == "keyword":
                score = len(query_terms.keys() & terms.keys())
            else:
                score = sum(weight * vector.get(term, 0) for term, weight in query_vector.items())
            if score > 0:
                results.append((policy, score))
        return sorted(results, key=lambda result: (-result[1], result[0]["id"]))[:limit]


def main():
    policies = load_data("policies.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hotel", required=True, choices=sorted({row["hotel"] for row in policies}))
    parser.add_argument("--method", choices=METHODS, default="tfidf")
    parser.add_argument("question")
    args = parser.parse_args()
    results = PolicySearch(policies).search(args.hotel, args.question, args.method)
    if not results:
        print("No matching policy passages. Try a different phrase or check the hotel's FAQ.")
    for rank, (policy, score) in enumerate(results, 1):
        print(f"{rank}. {policy['title']} (score {score:.3f})")
        print(f"   {policy['text']}")
        print(f"   Source: {policy['source_url'] or 'Fictional demo policy'}")


if __name__ == "__main__":
    main()

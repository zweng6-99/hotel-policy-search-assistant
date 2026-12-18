"""Evaluate the first three results against manually assigned relevance labels."""

from search import METHODS, PolicySearch, load_data


def main():
    engine = PolicySearch(load_data("policies.json"))
    cases = load_data("questions.json")
    for method in METHODS:
        ranks = []
        print(f"\n{method}")
        for case in cases:
            results = engine.search(case["hotel"], case["question"], method)
            rank = next(
                (index for index, (policy, _) in enumerate(results, 1)
                 if policy["id"] in case["relevant_ids"]),
                0,
            )
            ranks.append(rank)
            print(f"  {rank or 'miss':>4}  {case['hotel']}: {case['question']}")
        hits = sum(rank > 0 for rank in ranks)
        reciprocal_rank = sum(1 / rank for rank in ranks if rank) / len(ranks)
        print(f"Hit@3 = {hits}/{len(ranks)}, MRR@3 = {reciprocal_rank:.3f}")


if __name__ == "__main__":
    main()

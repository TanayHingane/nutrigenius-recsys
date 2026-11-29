import json
from statistics import median
from time import perf_counter

from recommender import DATA_DIR, Recommender

K = 5


def main():
    examples = json.loads((DATA_DIR / "queries.json").read_text(encoding="utf-8"))
    engine = Recommender()
    for method in ("keyword", "tfidf"):
        precisions = []
        recalls = []
        timings = []
        print(f"\n{method}")
        for example in examples:
            start = perf_counter()
            ranked = engine.rank(example["query"], limit=K, method=method)
            timings.append((perf_counter() - start) * 1000)
            relevant = set(example["relevant"])
            hits = len(relevant & {recipe.id for recipe, _ in ranked})
            precisions.append(hits / K)
            recalls.append(hits / len(relevant))
            print(f"  {example['query']}: {', '.join(recipe.id for recipe, _ in ranked) or '(no matches)'}")
        print(f"Precision@{K}: {sum(precisions) / len(examples):.3f}")
        print(f"Recall@{K}: {sum(recalls) / len(examples):.3f}")
        print(f"Median ranking latency: {median(timings):.3f} ms")


if __name__ == "__main__":
    main()

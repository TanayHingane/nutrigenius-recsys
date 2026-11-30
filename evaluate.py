import argparse
import json
from collections import defaultdict
from functools import partial
from statistics import mean, median
from time import perf_counter

from recommender import DATA_DIR, Recommender

K = 5


def load_examples(recipe_ids):
    examples = json.loads((DATA_DIR / "queries.json").read_text(encoding="utf-8"))
    seen = set()
    for example in examples:
        query = " ".join(example["query"].casefold().split())
        relevant = example["relevant"]
        if (
            not query
            or query in seen
            or example["split"] not in {"dev", "test"}
            or not relevant
            or len(set(relevant)) != len(relevant)
            or not set(relevant) <= recipe_ids
        ):
            raise ValueError(f"Invalid benchmark example: {example}")
        seen.add(query)
    return examples


def print_metrics(label, rows):
    print(
        f"  {label:12} n={len(rows):2} | "
        f"P@{K} {mean(row[0] for row in rows):.3f} | "
        f"R@{K} {mean(row[1] for row in rows):.3f} | "
        f"median {median(row[2] for row in rows):.3f} ms"
    )


def evaluate(rank, examples, verbose):
    rank("rice and lentils", limit=K)
    groups = defaultdict(list)
    for example in examples:
        query = example["query"]
        start = perf_counter()
        ranked = rank(query, limit=K)
        elapsed_ms = (perf_counter() - start) * 1000
        retrieved = [recipe.id for recipe, _ in ranked]
        relevant = set(example["relevant"])
        missed = relevant.difference(retrieved)
        hits = len(relevant) - len(missed)
        groups[example["category"]].append((hits / K, hits / len(relevant), elapsed_ms))
        if verbose:
            print(f"  {query}: {', '.join(retrieved) or '(none)'} | missed: {', '.join(sorted(missed)) or '-'}")

    print_metrics("overall", [row for group in groups.values() for row in group])
    for category, rows in sorted(groups.items()):
        print_metrics(category, rows)


def main():
    parser = argparse.ArgumentParser(description="Benchmark recipe ranking.")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--embeddings", action="store_true", help="Include the pretrained MiniLM ranker.")
    parser.add_argument("--verbose", action="store_true", help="Show rankings and missed labels.")
    args = parser.parse_args()

    engine = Recommender()
    recipe_ids = {recipe.id for recipe in engine.recipes}
    if len(recipe_ids) != len(engine.recipes):
        raise ValueError("Recipe IDs must be unique")
    examples = [row for row in load_examples(recipe_ids) if row["split"] == args.split]
    if not examples:
        raise ValueError(f"No queries for split {args.split}")

    rankers = {method: partial(engine.rank, method=method) for method in ("keyword", "tfidf")}
    if args.embeddings:
        try:
            from embeddings import EmbeddingRanker
        except ModuleNotFoundError as exc:
            if exc.name != "fastembed":
                raise
            parser.error("Install requirements-embeddings.txt to use --embeddings.")
        rankers["minilm"] = EmbeddingRanker(engine).rank

    print(f"{args.split} split · {len(examples)} queries · {len(engine.recipes)} recipes")
    for name, rank in rankers.items():
        print(f"\n{name}")
        evaluate(rank, examples, args.verbose)


if __name__ == "__main__":
    main()

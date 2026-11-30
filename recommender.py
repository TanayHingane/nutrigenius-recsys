import csv
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = Path(__file__).resolve().parent / "data"


@dataclass(frozen=True)
class Recipe:
    id: str
    name: str
    description: str


class Recommender:
    def __init__(self):
        with (DATA_DIR / "recipes.csv").open(encoding="utf-8", newline="") as file:
            self.recipes = [Recipe(**row) for row in csv.DictReader(file)]

        self.vectorizer = TfidfVectorizer()
        self.tokenize = self.vectorizer.build_analyzer()
        self.documents = [f"{recipe.name} {recipe.description}" for recipe in self.recipes]
        self.matrix = self.vectorizer.fit_transform(self.documents)
        self.tokens = [set(self.tokenize(document)) for document in self.documents]

    def rank(self, query: str, limit: int = 5, method: str = "tfidf"):
        if method == "keyword":
            query_tokens = set(self.tokenize(query))
            scores = [len(query_tokens & tokens) for tokens in self.tokens]
        elif method == "tfidf":
            query_matrix = self.vectorizer.transform([query])
            scores = cosine_similarity(query_matrix, self.matrix)[0]
        else:
            raise ValueError(f"Unknown ranking method: {method}")

        ranked = sorted(
            zip(self.recipes, scores),
            key=lambda result: (-result[1], result[0].id),
        )
        return [(recipe, float(score)) for recipe, score in ranked if score > 0][:limit]

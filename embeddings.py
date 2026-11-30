from fastembed import TextEmbedding
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class EmbeddingRanker:
    def __init__(self, engine):
        self.recipes = engine.recipes
        self.model = TextEmbedding(MODEL_NAME, threads=1)
        self.matrix = list(self.model.embed(engine.documents))

    def rank(self, query, limit=5):
        vector = next(self.model.embed([query]))
        scores = cosine_similarity([vector], self.matrix)[0]
        ranked = sorted(
            zip(self.recipes, scores),
            key=lambda result: (-result[1], result[0].id),
        )
        return [(recipe, float(score)) for recipe, score in ranked[:limit]]

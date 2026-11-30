from typing import Annotated, Literal

from fastapi import FastAPI, Query

from recommender import Recommender

app = FastAPI(title="NutriGenius Recipe Search", version="0.2.0")
engine = Recommender()


@app.get("/recommend")
def recommend(
    query: Annotated[str, Query(min_length=1, max_length=200)],
    method: Literal["keyword", "tfidf"] = "keyword",
    limit: Annotated[int, Query(ge=1, le=5)] = 5,
):
    return {
        "query": query,
        "method": method,
        "results": [
            {"id": recipe.id, "name": recipe.name, "score": round(score, 4)}
            for recipe, score in engine.rank(query, limit, method)
        ],
    }

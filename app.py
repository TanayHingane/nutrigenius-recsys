from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Query

from fastapi.staticfiles import StaticFiles

from recommender import Recommender

app = FastAPI(title="NutriGenius Recipe Search", version="0.3.0")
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


@app.get("/healthz", include_in_schema=False)
def health():
    return {"status": "ok"}


frontend = Path(__file__).resolve().parent / "frontend" / "out"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="demo")

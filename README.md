# NutriGenius Recipe Search

A small machine learning project that compares **keyword overlap** with **TF-IDF and cosine similarity** for ranking Indian recipes. Run the evaluation to reproduce the comparison or try the FastAPI service locally.

## Run locally

Use Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python evaluate.py
python -m uvicorn app:app --reload
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Once the server starts, try [the interactive API docs](http://127.0.0.1:8000/docs).

```bash
curl "http://127.0.0.1:8000/recommend?query=quick%20Maharashtrian%20breakfast&limit=3&method=tfidf"
```

The API defaults to keyword overlap, which scored higher in v1. With `method=tfidf`, it ranks **Kanda poha**, **Masala omelette**, and **Rava upma** for this query. It returns up to five matches, each with a recipe ID, name, and ranking score. Queries with no matching terms return an empty list.

## Evaluation

Both methods use recipe titles and descriptions and run against the same 10 manually labeled queries. Precision@5 divides relevant hits by five even when fewer results are returned. Recall@5 divides hits by the number of labeled relevant recipes per query. The script averages both metrics across queries.

| Method | Precision@5 | Recall@5 |
| --- | ---: | ---: |
| Keyword overlap | 0.420 | 1.000 |
| TF-IDF + cosine similarity | 0.380 | 0.875 |

**Keyword overlap won on this fixture.** For “quick Maharashtrian breakfast,” TF-IDF ranked recipes that match “quick” and “breakfast” ahead of Misal pav, which was labeled relevant. Both rankers are lexical and can miss matches when query words differ from the catalog text. The evaluation also reports median in-process ranking latency, excluding HTTP overhead and index initialization.

## Data and project structure

- `data/recipes.csv` contains 24 recipe names with short descriptions written for this demo.
- `data/queries.json` contains 10 queries and manually assigned relevance labels.
- `recommender.py` implements both rankers with deterministic tie-breaking.
- `evaluate.py` prints query-level rankings, quality metrics, and timing.
- `app.py` exposes both rankers through FastAPI.

The labels come from a small, hand-curated fixture. Treat these scores as a reproducible demonstration and expand the evaluation set before drawing broader conclusions.

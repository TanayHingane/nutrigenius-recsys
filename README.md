# NutriGenius Recipe Search

Search a curated catalog of 96 Indian recipes. This project compares keyword overlap, TF-IDF, and pretrained sentence embeddings on 70 manually labeled queries, with a FastAPI endpoint for the lexical rankers.

## V2 benchmark

Results on 40 held-out queries. The other 30 queries form the development split and include the 10 original v1 queries.

| Ranker | Precision@5 | Recall@5 | Median ranking time |
| --- | ---: | ---: | ---: |
| Keyword overlap | 0.215 | 0.929 | 0.036 ms |
| **TF-IDF + cosine similarity** | **0.220** | **0.946** | 0.391 ms |
| MiniLM + cosine similarity | 0.210 | 0.921 | 4.262 ms |

TF-IDF led overall. The differences are small on this hand-labeled dataset, and MiniLM was better on some queries that describe a dish indirectly.

- **“a crispy snack shaped like a triangle”** · MiniLM ranked samosa first. Both lexical rankers missed it in their top five.
- **“Maharashtrian besan main dish”** · TF-IDF retrieved both zunka and pithla. Keyword overlap missed pithla, and MiniLM missed zunka.

## Reproduce the results

Use Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-embeddings.txt
python evaluate.py --split dev --embeddings
python evaluate.py --split test --embeddings --verbose
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The first embedding run downloads [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) through FastEmbed. The model runs on CPU with one ONNX inference thread. For a lexical-only run, install `requirements.txt` and omit `--embeddings`.

All three methods rank the same recipe titles and descriptions. Keyword overlap counts shared unique tokens. TF-IDF weights tokens by their frequency across the catalog and ranks by cosine similarity. MiniLM embeds each recipe once and compares query and recipe vectors with cosine similarity. Ties break by recipe ID.

Precision@5 divides relevant hits by five, even when fewer results are returned. Recall@5 divides hits by the number of labeled relevant recipes. Both scores are macro-averaged over queries. Timing measures warmed-up, in-process ranking, including query encoding and sorting, with model loading, catalog indexing, and HTTP overhead excluded. The reported latency is from one local CPU run.

The recipe descriptions and query labels were written for this demo. Query texts are disjoint between splits, and both splits search the same catalog. Many queries have only one labeled relevant recipe, which caps their Precision@5 at 0.20. The benchmark is small and the relevance labels may omit valid matches, so the scores measure agreement with this fixture.

## Try the API locally

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
curl "http://127.0.0.1:8000/recommend?query=quick%20Maharashtrian%20breakfast&limit=3&method=tfidf"
```

[Interactive API docs](http://127.0.0.1:8000/docs) are available while the server is running. The endpoint accepts `keyword` (the default) or `tfidf`. MiniLM is available in the benchmark.

## Repository layout

| Path | Purpose |
| --- | --- |
| `data/recipes.csv` | Recipe titles and searchable descriptions |
| `data/queries.json` | Relevance judgments, query categories, and development/test split |
| `recommender.py` | Keyword and TF-IDF rankers |
| `embeddings.py` | Optional pretrained MiniLM ranker |
| `evaluate.py` | Per-split, per-category, and per-query evaluation |
| `app.py` | FastAPI service |

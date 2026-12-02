from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Query
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from recommender import Recommender

app = FastAPI(title="NutriGenius Recipe Search", version="0.3.0", docs_url=None)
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


frontend_dir = Path(__file__).resolve().parent / "frontend"
brand_dir = frontend_dir / "public" / "brand"
navigation = (brand_dir / "nav.html").read_text(encoding="utf-8").replace(
    'data-nav="docs"', 'aria-current="page"'
)
app.mount("/brand", StaticFiles(directory=brand_dir), name="brand")


@app.get("/docs", include_in_schema=False)
def docs():
    page = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="NutriGenius · API Docs",
        swagger_favicon_url="/brand/logo.webp",
        swagger_ui_parameters={"docExpansion": "full"},
    )
    html = page.body.decode("utf-8")
    html = html.replace(
        "</head>",
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="stylesheet" href="/brand/theme.css">'
        '<link rel="stylesheet" href="/brand/docs.css"></head>',
    )
    html = html.replace(
        "<body>",
        f'<body>{navigation}<main class="docs-intro">'
        '<h1>API documentation</h1>'
        '<p>Try a recipe query and compare keyword overlap with TF-IDF.</p></main>',
    )
    return HTMLResponse(html)


frontend = frontend_dir / "out"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="demo")

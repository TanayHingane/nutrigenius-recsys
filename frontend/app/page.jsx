"use client";

import { useState } from "react";

const examples = ["Quick Maharashtrian breakfast", "Chickpea curry", "Coconut rice"];

export default function Home() {
  const [query, setQuery] = useState("");
  const [method, setMethod] = useState("tfidf");
  const [results, setResults] = useState(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function search(value) {
    if (!value.trim() || pending) return;
    setQuery(value);
    setPending(true);
    setResults(null);
    setError("");
    try {
      const params = new URLSearchParams({ query: value.trim(), method });
      const response = await fetch("/recommend?" + params);
      if (!response.ok) throw new Error("Search request failed");
      setResults(await response.json());
    } catch {
      setError("Search is unavailable. Try again in a moment.");
    } finally {
      setPending(false);
    }
  }

  return (
    <main>
      <header>
        <strong>NutriGenius</strong>
        <nav aria-label="Project links">
          <a href="/docs">API docs</a>
          <a href="https://github.com/TanayHingane/nutrigenius-recsys">GitHub ↗</a>
        </nav>
      </header>
      <section className="hero">
        <h1>Find an Indian<br /><em>recipe.</em></h1>
        <p>Search by dish, ingredient, or craving. Switch rankers to see what each brings to the top.</p>
        <form onSubmit={(event) => { event.preventDefault(); search(query); }}>
          <label htmlFor="query">Recipe search</label>
          <div className="search">
            <input id="query" value={query} maxLength={200} onChange={(event) => setQuery(event.target.value)} placeholder="e.g. spicy chickpea curry" required />
            <button disabled={pending || !query.trim()}>{pending ? "Searching…" : "Search"}</button>
          </div>
          <div className="options">
            <div className="examples" aria-label="Example searches">
              {examples.map((example) => <button key={example} type="button" disabled={pending} onClick={() => search(example)}>{example}</button>)}
            </div>
            <label className="method">
              Ranker
              <select value={method} onChange={(event) => setMethod(event.target.value)}>
                <option value="tfidf">TF-IDF</option>
                <option value="keyword">Keyword overlap</option>
              </select>
            </label>
          </div>
        </form>
      </section>

      <section className="results" aria-label="Search results" aria-live="polite" aria-busy={pending}>
        {error && <p role="alert">{error}</p>}
        {results && <>
          <h2>{results.results.length ? "Top matches" : "No matches"}</h2>
          <p>“{results.query}” · {results.method === "tfidf" ? "TF-IDF" : "Keyword overlap"}</p>
          {results.results.length ? <ol>{results.results.map((recipe) =>
            <li key={recipe.id}><strong>{recipe.name}</strong><span>Score {recipe.score}</span></li>
          )}</ol> : <p>Try a dish name or a different ingredient.</p>}
        </>}
      </section>
      <aside aria-labelledby="benchmark">
        <h2 id="benchmark">How the rankers compare</h2>
        <p>Precision@5 on 40 held-out queries</p>
        <dl>
          <div><dt>Keyword overlap</dt><dd>0.215</dd></div>
          <div><dt>TF-IDF</dt><dd>0.220</dd></div>
          <div><dt>MiniLM <small>(benchmark only)</small></dt><dd>0.210</dd></div>
        </dl>
        <a href="https://github.com/TanayHingane/nutrigenius-recsys#v2-benchmark">Read the benchmark ↗</a>
      </aside>
    </main>
  );
}

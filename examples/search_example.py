"""Search across 50,000+ hours of podcast content."""

from contentflow import ContentFlow

client = ContentFlow(api_key="pk_live_...")

# Hybrid search (keyword + semantic)
results = client.search.hybrid(
    "AI fundraising strategies",
    limit=5,
    alpha=0.7,  # lean toward semantic
)
print(f"Found {results.found} results in {results.search_time_ms}ms\n")
for r in results.results:
    print(f"  [{r.rrf_score:.3f}] {r.title}")
    print(f"           {r.best_chunk_text[:120]}...\n")

# Semantic search (pure meaning-based)
semantic = client.search.semantic(
    "how to handle investor objections during fundraising",
    limit=3,
)
print(f"\nSemantic results (reranked: {semantic.reranked}):")
for r in semantic.results:
    print(f"  [{r.score:.3f}] {r.title} — {r.best_chunk_speaker}")
    print(f"           {r.best_chunk_text[:120]}...\n")

# Search with filters
filtered = client.search.hybrid(
    "product-market fit",
    topic_ids="top-001,top-002",
    date_from="2024-01-01",
    limit=10,
)
print(f"Filtered results: {filtered.found}")

client.close()

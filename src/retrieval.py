import config
from embeddings import generate_embedding
from db import query_similar


def retrieve_chunks(query):
    # 1. Generate embedding untuk query
    query_emb = generate_embedding(query)

    if not query_emb:
        return []

    # 2. Query ke PostgreSQL (pgvector)
    results = query_similar(query_emb, config.TOP_K)

    # results = [(content, similarity), ...]
    if not results:
        return []

    # 3. DEBUG: tampilkan top similarity
    print("\n[DEBUG] Top similarity results:")
    for content, score in results:
        print(f"{score:.4f} → {content[:80]}...")

    # 4. Filter dengan relevance threshold
    filtered = [
        (content, score)
        for content, score in results
        if score >= config.RELEVANCE_THRESHOLD
    ]

    return filtered
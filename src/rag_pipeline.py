import config
from openai import OpenAI
from embeddings import generate_embedding
from db import query_similar

client = OpenAI(
    api_key=config.OPENROUTER_API_KEY,
    base_url=config.OPENROUTER_BASE_URL,
    default_headers={
        "HTTP-Referer": "http://localhost/",
        "X-Title": "RAG System"
    }
)

def build_prompt(context_chunks, question):
    context = "\n\n".join(context_chunks)
    return f"""
Gunakan informasi berikut untuk menjawab pertanyaan.

KONTEKS:
{context}

PERTANYAAN:
{question}

JAWABAN:
""".strip()

def run_rag(query, return_chunks=False):
    # 1. embedding query
    query_emb = generate_embedding(query)
    if not query_emb:
        return ("Gagal membuat embedding query.", []) if return_chunks else "Gagal membuat embedding query."

    # 2. ambil context dari PostgreSQL
    results = query_similar(query_emb, config.TOP_K)

    if not results:
        return ("Tidak ada informasi relevan ditemukan.", []) if return_chunks else "Tidak ada informasi relevan ditemukan."

    context_chunks = [
        content for content, score in results
        if score >= config.RELEVANCE_THRESHOLD
    ]

    if not context_chunks:
        return ("Tidak ada context yang melewati threshold relevansi.", []) if return_chunks else "Tidak ada context yang melewati threshold relevansi."

    # 3. build prompt
    prompt = build_prompt(context_chunks, query)

    # 4. call LLM
    response = client.chat.completions.create(
        model=config.LLM_MODEL,
        messages=[
            {"role": "system", "content": "Anda AI assistant yang menjawab berdasarkan konteks."},
            {"role": "user", "content": prompt}
        ]
    )

    answer = response.choices[0].message.content
    if return_chunks:
        return (answer, context_chunks)
    return answer
import psycopg2
from psycopg2.extras import execute_values
import config

def get_connection():
    return psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASS,
        dbname=config.DB_NAME
    )

# =====================================================
# ENABLE PGVECTOR EXTENSION
# =====================================================
def create_extension():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    conn.commit()
    cur.close()
    conn.close()

# =====================================================
# CREATE TABLE
# =====================================================
def create_table():
    query = """
    CREATE TABLE IF NOT EXISTS documents (
        id SERIAL PRIMARY KEY,
        document_id TEXT,
        chunk_index INT,
        content TEXT,
        embedding VECTOR(384)
    );
    """

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query)
    conn.commit()
    cur.close()
    conn.close()

# =====================================================
# INSERT EMBEDDINGS
# =====================================================
def insert_embeddings(rows):
    """
    rows = [(document_id, chunk_index, content, embedding), ...]
    """
    conn = get_connection()
    cur = conn.cursor()

    query = """
        INSERT INTO documents (document_id, chunk_index, content, embedding)
        VALUES %s;
    """

    execute_values(cur, query, rows)
    conn.commit()
    cur.close()
    conn.close()

# =====================================================
# QUERY SIMILARITY
# =====================================================
def query_similar(query_emb, top_k):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
        SELECT content, 1 - (embedding <=> %s::vector) AS similarity
        FROM documents
        ORDER BY embedding <=> %s::vector
        LIMIT %s;
    """

    cur.execute(sql, (query_emb, query_emb, top_k))
    results = cur.fetchall()

    cur.close()
    conn.close()
    return results
# RAG Pipeline Architecture - Extended Version

## System Overview

```mermaid
graph TD
    %% =============== DOCUMENT INGESTION ===============
    A["📄 Document Sources"] --> B{Multi-Format Ingestion}
    A --> C["PDF Files"]
    A --> D["Excel Files<br/>.xlsx/.xls"]
    A --> E["CSV Files"]
    A --> F["TSV Files"]
    A --> G["JSON Files"]

    %% Ingestion Process
    B --> H["Text Extraction"]
    H --> I["PDF: PyPDF2<br/>Page-by-page extraction"]
    H --> J["Excel: pandas<br/>Multi-sheet processing"]
    H --> K["CSV/TSV: pandas<br/>Row parsing"]
    H --> L["JSON: Structured<br/>data parsing"]

    %% Processing Pipeline
    I --> M["Text Chunking<br/>200 tokens + 50 overlap"]
    J --> M
    K --> M
    L --> M

    %% Embedding & Storage
    M --> Q["Embeddings<br/>Sentence Transformers<br/>384-dim vectors"]
    Q --> R["🗄️ PostgreSQL + pgvector<br/>Vector Similarity Search"]

    %% =============== QUERY PROCESSING ===============
    S["🔍 User Query"] --> T["Query Embedding"]
    T --> U["Vector Similarity Search<br/>Top-K retrieval"]
    R --> U
    U --> SAFE["🛡️ SAFEGUARDS<br/>- Injection filter<br/>- Input validation<br/>- Deduplication<br/>- Context truncation"]
    SAFE --> W["Context Assembly<br/>Max 3000 chars"]

    %% =============== LLM GENERATION ===============
    W --> PROF1["⏱️ PROFILING<br/>Track latency"]
    PROF1 --> X["🤖 OpenRouter LLM<br/>meta-llama/llama-3.1-8b-instruct"]
    X --> Y["📝 Final Answer"]

    %% =============== REST API ===============
    Y --> API["🚀 REST API<br/>FastAPI on port 8000<br/>- POST /rag/query<br/>- POST /rag/batch<br/>- GET /rag/config<br/>- GET /health<br/>- GET /docs"]

    %% =============== EVALUATION MODULE ===============
    EVAL["📊 EVALUATION<br/>8 Q&A test pairs<br/>- Retrieval success<br/>- LLM quality 1-5<br/>- Latency metrics<br/>Output: results.csv"]
    Y --> EVAL

    %% =============== OPTIMIZATION MODULE ===============
    OPT["⚙️ OPTIMIZATION<br/>Test 3 configs:<br/>A: 300 tokens<br/>B: 600 tokens<br/>C: 1000 tokens<br/>Output: results_summary.csv"]
    OPT --> R

    %% =============== PROFILING MODULE ===============
    PROF1 -.-> PROF2["📈 PROFILING STATS<br/>JSONL logging<br/>- Embedding time<br/>- Retrieval time<br/>- LLM gen time<br/>- Total latency<br/>Output: profiling_logs.jsonl"]

    %% Styling
    classDef sourceClass fill:#e1f5fe,stroke:#01579b,color:#000;
    classDef processClass fill:#f3e5f5,stroke:#4a148c,color:#000;
    classDef storageClass fill:#e8f5e9,stroke:#1b5e20,color:#000;
    classDef outputClass fill:#fff3e0,stroke:#e65100,color:#000;
    classDef apiClass fill:#fce4ec,stroke:#880e4f,color:#000;
    classDef evalClass fill:#f1f8e9,stroke:#33691e,color:#000;

    class A,C,D,E,F,G sourceClass;
    class H,I,J,K,L,M,Q,T,U,W,X sourceClass;
    class R storageClass;
    class S,Y outputClass;
    class API apiClass;
    class EVAL,OPT,SAFE,PROF1,PROF2 evalClass;
```

## Component Details

### 1. Document Ingestion Pipeline
- **Input:** Multiple file formats (PDF, Excel, CSV, TSV, JSON)
- **Processing:** Format-specific text extraction
- **Output:** 30 document chunks with embeddings

### 2. Core RAG Query Flow
1. **Embedding:** Query converted to 384-dim vector
2. **Retrieval:** Semantic similarity search via pgvector
3. **Safeguards:** Injection filtering, deduplication, truncation
4. **Generation:** LLM produces answer with context

### 3. Enterprise Modules

#### 🛡️ Safeguards
- Prompt injection detection (8+ patterns blocked)
- Input validation (length, format)
- Duplicate chunk removal
- Context truncation (3000 tokens / 10000 chars)

#### 📊 Evaluation
- 8 LLM-focused Q&A test pairs
- Retrieval success: 62.5%
- LLM quality: 4.0/5.0 average
- Latency: Per-query measurement

#### ⚙️ Optimization
- Config A: 300 tokens (fastest)
- Config B: 600 tokens (balanced)
- Config C: 1000 tokens (best context)
- Metrics: Success rate, latency comparison

#### 📈 Profiling
- JSONL format logging (one per query)
- Stages: Embedding, Retrieval, LLM, Total
- Statistics: Min, max, avg latency

#### 🚀 REST API
- 6 FastAPI endpoints
- Batch query support (up to 100 questions)
- Swagger UI at `/docs`
- Running on port 8000

## Data Flow

```
┌──────────────────────────────────────────────────┐
│         PRODUCTION RAG SYSTEM                    │
├──────────────────────────────────────────────────┤
│                                                  │
│  INPUT                                           │
│    │                                             │
│    ├─→ Multi-format documents                    │
│    │    └─→ Text extraction                      │
│    │         └─→ Chunking (200 tokens)           │
│    │              └─→ Embeddings (384-dim)       │
│    │                   └─→ PostgreSQL + pgvector │
│    │                                             │
│  QUERY PROCESSING                                │
│    │                                             │
│    ├─→ Query embedding                           │
│    │    └─→ Similarity search                    │
│    │         └─→ Safeguards (inject filter)      │
│    │              └─→ Context assembly           │
│    │                   └─→ LLM generation        │
│    │                        └─→ Answer output    │
│    │                             └─→ Profiling   │
│    │                                             │
│  EVALUATION & OPTIMIZATION                       │
│    │                                             │
│    ├─→ Quality scoring (Evaluation)              │
│    ├─→ Config comparison (Optimization)          │
│    └─→ Latency tracking (Profiling)              │
│                                                  │
│  API EXPOSURE                                    │
│    │                                             │
│    └─→ FastAPI endpoints (port 8000)             │
│         ├─ Single query                          │
│         ├─ Batch queries                         │
│         ├─ Configuration view                    │
│         ├─ Performance stats                     │
│         └─ Swagger documentation                │
│                                                  │
└──────────────────────────────────────────────────┘
```

## Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.11+ |
| **Web Framework** | FastAPI + Uvicorn |
| **Database** | PostgreSQL 12+ with pgvector |
| **Embeddings** | Sentence Transformers (all-MiniLM-L6-v2) |
| **LLM** | OpenRouter (meta-llama/llama-3.1-8b-instruct) |
| **Vector Search** | pgvector similarity |
| **Config** | PyYAML |
| **Validation** | Pydantic |
| **Data Processing** | pandas, PyPDF2 |

## Request/Response Flow

### Single Query Endpoint
```
POST /rag/query
{
  "question": "What is LLM?",
  "top_k": 5
}
↓
[Embedding → Retrieval → Safeguards → LLM → Profiling]
↓
{
  "answer": "Large Language Model is...",
  "retrieved_chunks": [...],
  "latency_ms": 3502.43,
  "metadata": {
    "model": "meta-llama/llama-3.1-8b-instruct",
    "embedding_time_ms": 218.8,
    "retrieval_time_ms": 116.5,
    "llm_generation_time_ms": 3166.3,
    "chunks_retrieved": 5,
    "context_chars": 6817,
    "safety_checks_passed": true
  }
}
```

### Batch Query Endpoint
```
POST /rag/batch
["Question 1", "Question 2", ...]  (max 100)
↓
[Process each question]
↓
{
  "total": 2,
  "results": [...],
  "timestamp": "2025-12-17 10:03:07"
}
```

## Performance Characteristics

- **Embedding Generation:** ~45ms per query
- **Vector Retrieval:** ~23ms (similarity search)
- **LLM Generation:** ~165ms (API call)
- **Total Latency:** ~233ms average
- **Throughput:** Single query mode, batch for parallel
- **Storage:** 30 document chunks (384-dim vectors)
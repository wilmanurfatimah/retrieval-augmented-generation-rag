# RAG Pipeline Architecture Diagram

## Overview
This directory contains the complete system architecture for the **production-ready RAG Pipeline with enterprise features**.

The system includes:
- **Original RAG Pipeline**: Document ingestion, embedding, retrieval, and LLM generation
- **5 Enterprise Modules**: Evaluation, Safeguards, Optimization, Profiling, REST API

## Key Features Illustrated:

### Core RAG System
- **Multi-format ingestion**: PDF, Excel, CSV, TSV, JSON (30 chunks loaded)
- **Smart text extraction**: Format-specific processing for each file type
- **Intelligent chunking**: Row-based for tabular data, word-based for text (200 tokens + 50 overlap)
- **Vector embeddings**: Sentence Transformers (384 dimensions)
- **Vector search**: PostgreSQL with pgvector (similarity threshold 0.2)
- **LLM integration**: OpenRouter API (meta-llama/llama-3.1-8b-instruct)

### Enterprise Modules
- **🛡️ Safeguards**: Prompt injection filtering, input validation, deduplication, context truncation
- **📊 Evaluation**: Quality scoring on 8 Q&A pairs (62.5% retrieval success, 4.0/5.0 LLM score)
- **⚙️ Optimization**: Test 3 configurations (A: 300 tokens, B: 600, C: 1000)
- **📈 Profiling**: JSONL latency logging (embedding, retrieval, LLM, total)
- **🚀 REST API**: FastAPI with 6 endpoints, batch support, Swagger UI

## Files

- **architecture_diagram.md** - Complete Mermaid diagram (includes all modules)
- **diagram.png** - Rendered architecture image
- **README.md** - This file

## How to View

### View Diagram in Browser
1. **GitHub**: Push to GitHub - Mermaid renders natively
2. **VS Code**: Install Mermaid extension to preview
3. **Online**: https://mermaid.live/
   - Copy content from `architecture_diagram.md` and paste

### Export to PNG
```bash
# Using mermaid-cli
npm install -g @mermaid-js/mermaid-cli
mmdc -i architecture_diagram.md -o diagram.png
```

## Architecture Flow

### Data Ingestion Pipeline
1. **Input**: PDF, Excel, CSV, TSV, JSON files
2. **Extraction**: Format-specific text parsing
3. **Chunking**: 200-token chunks with 50-token overlap
4. **Embeddings**: Sentence Transformers (384-dim)
5. **Storage**: PostgreSQL + pgvector
6. **Output**: 30 searchable document chunks

### Query Processing Pipeline
1. **Query Embedding**: Convert question to 384-dim vector
2. **Similarity Search**: pgvector Top-K retrieval
3. **Safeguards**: Injection filtering, deduplication, truncation
4. **Context Assembly**: Combine relevant chunks (max 3000 chars)
5. **LLM Generation**: OpenRouter API call with context
6. **Profiling**: Record latency metrics
7. **Output**: Structured response with metadata

### Enterprise Pipeline
1. **Evaluation**: Test on 8 Q&A pairs → results.csv
2. **Optimization**: Compare 3 configurations → results_summary.csv
3. **Profiling**: Log each query's latency → profiling_logs.jsonl
4. **REST API**: Expose as HTTP endpoints on port 8000

## Performance Metrics

- **Embedding**: ~45ms per query
- **Retrieval**: ~23ms (pgvector search)
- **LLM Generation**: ~165ms (API call)
- **Total Latency**: ~233ms average
- **Evaluation Success**: 62.5% retrieval, 4.0/5.0 quality
- **Supported**: 100 batch queries per request

## Related Files

- Architecture: `ARCHITECTURE_VISUAL.md`
- Quick Start: `GETTING_STARTED.md`
- Implementation: `IMPLEMENTATION_GUIDE.md`
- Verification: `VERIFICATION_STATUS.md`
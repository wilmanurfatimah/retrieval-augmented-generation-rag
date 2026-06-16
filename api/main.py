"""
FastAPI REST API for RAG Pipeline
Provides endpoints for querying the RAG system
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import time

from .rag_service import RAGService

# Initialize FastAPI app
app = FastAPI(
    title="RAG Pipeline API",
    description="Production-ready REST API for RAG system with profiling and safeguards",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG service
rag_service = RAGService()


# =====================================================
# REQUEST/RESPONSE MODELS
# =====================================================

class RAGQueryRequest(BaseModel):
    """Request model for RAG query"""
    question: str
    top_k: Optional[int] = 5
    
    class Config:
        example = {
            "question": "What is the chunk size for document processing?",
            "top_k": 5
        }


class MetadataResponse(BaseModel):
    """Metadata in response"""
    model: Optional[str] = None
    embedding_time_ms: Optional[float] = None
    retrieval_time_ms: Optional[float] = None
    llm_generation_time_ms: Optional[float] = None
    chunks_retrieved: Optional[int] = None
    context_chars: Optional[int] = None
    safety_checks_passed: Optional[bool] = None
    error: Optional[str] = None


class RAGQueryResponse(BaseModel):
    """Response model for RAG query"""
    answer: str
    retrieved_chunks: List[str]
    latency_ms: float
    metadata: MetadataResponse
    
    class Config:
        example = {
            "answer": "The chunk size for document processing is 200 tokens.",
            "retrieved_chunks": ["...", "..."],
            "latency_ms": 234.5,
            "metadata": {
                "model": "meta-llama/llama-3.1-8b-instruct",
                "embedding_time_ms": 45.2,
                "retrieval_time_ms": 23.1,
                "llm_generation_time_ms": 165.3,
                "chunks_retrieved": 3,
                "context_chars": 1245,
                "safety_checks_passed": True
            }
        }


class ProfilingStatsResponse(BaseModel):
    """Response model for profiling statistics"""
    total_queries: int
    total_latency: Optional[Dict[str, float]] = None
    embedding: Optional[Dict[str, float]] = None
    retrieval: Optional[Dict[str, float]] = None
    llm_generation: Optional[Dict[str, float]] = None


class HealthCheckResponse(BaseModel):
    """Response model for health check"""
    status: str
    timestamp: str


# =====================================================
# ENDPOINTS
# =====================================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "message": "RAG Pipeline API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "operational"
    }


@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }


@app.post("/rag/query", response_model=RAGQueryResponse, tags=["RAG"])
async def rag_query(request: RAGQueryRequest) -> RAGQueryResponse:
    """
    Main RAG query endpoint
    
    Accepts a question and returns:
    - Generated answer
    - Retrieved chunks used for context
    - Latency metrics
    - Safety and profiling metadata
    """
    try:
        # Validate input
        if not request.question or not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )
        
        if len(request.question) > 2000:
            raise HTTPException(
                status_code=400,
                detail="Question exceeds maximum length (2000 characters)"
            )
        
        if request.top_k < 1 or request.top_k > 20:
            raise HTTPException(
                status_code=400,
                detail="top_k must be between 1 and 20"
            )
        
        # Process query
        result = rag_service.query(
            question=request.question,
            top_k=request.top_k
        )
        
        return RAGQueryResponse(
            answer=result["answer"],
            retrieved_chunks=result["retrieved_chunks"],
            latency_ms=result["latency_ms"],
            metadata=MetadataResponse(**result["metadata"])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)[:100]}"
        )


@app.get("/rag/profiling/stats", response_model=ProfilingStatsResponse, tags=["Profiling"])
async def get_profiling_stats():
    """
    Get profiling statistics
    
    Returns aggregated latency metrics from all processed queries
    """
    try:
        stats = rag_service.get_profiling_stats()
        
        return ProfilingStatsResponse(
            total_queries=stats.get("total_queries", 0),
            total_latency=stats.get("total_latency", {}),
            embedding=stats.get("embedding", {}),
            retrieval=stats.get("retrieval", {}),
            llm_generation=stats.get("llm_generation", {})
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving statistics: {str(e)[:100]}"
        )


@app.post("/rag/batch", tags=["RAG"])
async def rag_batch_query(questions: List[str]):
    """
    Batch query endpoint
    
    Process multiple questions at once
    """
    try:
        if not questions:
            raise HTTPException(
                status_code=400,
                detail="Questions list cannot be empty"
            )
        
        if len(questions) > 100:
            raise HTTPException(
                status_code=400,
                detail="Maximum 100 questions per batch"
            )
        
        results = []
        for question in questions:
            result = rag_service.query(question=question)
            results.append(result)
        
        return {
            "total": len(results),
            "results": results,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing batch: {str(e)[:100]}"
        )


@app.get("/rag/config", tags=["Configuration"])
async def get_config():
    """
    Get current RAG configuration
    """
    import sys
    sys.path.insert(0, "../src")
    import config
    
    return {
        "chunk_size": config.CHUNK_SIZE,
        "chunk_overlap": config.CHUNK_OVERLAP,
        "top_k": config.TOP_K,
        "relevance_threshold": config.RELEVANCE_THRESHOLD,
        "max_context_chars": config.MAX_CONTEXT_CHARS,
        "llm_model": config.LLM_MODEL
    }


# =====================================================
# ERROR HANDLERS
# =====================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }


# =====================================================
# APP STARTUP/SHUTDOWN
# =====================================================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("RAG Pipeline API starting up...")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("RAG Pipeline API shutting down...")
    # Print final stats
    stats = rag_service.get_profiling_stats()
    if stats:
        print(f"\nFinal Stats - Total Queries: {stats.get('total_queries', 0)}")

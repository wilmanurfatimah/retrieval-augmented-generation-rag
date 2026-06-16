"""
RAG Service - Core business logic for REST API
Integrates pipeline, profiling, and safeguards
"""
import time
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_pipeline import run_rag
import config
from embeddings import generate_embedding
from db import query_similar
from profiling.profiler import ProfilerContext, get_profiler
from safeguards.safeguards import get_safeguards_manager


class RAGService:
    """RAG service with profiling, safeguards, and optimization"""
    
    def __init__(self):
        self.safeguards = get_safeguards_manager()
        self.profiler = get_profiler()
        self.model = config.LLM_MODEL
    
    def query(self, 
              question: str, 
              top_k: int = config.TOP_K) -> Dict[str, Any]:
        """
        Process a RAG query with profiling and safeguards
        
        Returns:
            {
                "answer": str,
                "retrieved_chunks": List[str],
                "latency_ms": float,
                "metadata": {
                    "model": str,
                    "embedding_time_ms": float,
                    "retrieval_time_ms": float,
                    "llm_time_ms": float,
                    "chunks_retrieved": int,
                    "context_chars": int,
                    "safety_checks_passed": bool
                }
            }
        """
        start_total = time.perf_counter()
        
        # Validate input
        is_valid, error_msg = self.safeguards.validate_question(question)
        if not is_valid:
            return {
                "answer": f"Invalid query: {error_msg}",
                "retrieved_chunks": [],
                "latency_ms": (time.perf_counter() - start_total) * 1000,
                "metadata": {
                    "error": error_msg,
                    "safety_checks_passed": False
                }
            }
        
        retrieved_chunks = []
        answer = ""
        embedding_time = 0
        retrieval_time = 0
        llm_time = 0
        
        try:
            # Step 1: Generate embedding
            start_embedding = time.perf_counter()
            query_embedding = generate_embedding(question)
            embedding_time = (time.perf_counter() - start_embedding) * 1000
            
            if not query_embedding:
                return {
                    "answer": "Failed to generate embedding",
                    "retrieved_chunks": [],
                    "latency_ms": (time.perf_counter() - start_total) * 1000,
                    "metadata": {
                        "error": "Embedding generation failed",
                        "embedding_time_ms": embedding_time
                    }
                }
            
            # Step 2: Retrieve similar chunks
            start_retrieval = time.perf_counter()
            results = query_similar(query_embedding, top_k)
            retrieval_time = (time.perf_counter() - start_retrieval) * 1000
            
            if not results:
                return {
                    "answer": self.safeguards.get_fallback_message(),
                    "retrieved_chunks": [],
                    "latency_ms": (time.perf_counter() - start_total) * 1000,
                    "metadata": {
                        "model": self.model,
                        "embedding_time_ms": embedding_time,
                        "retrieval_time_ms": retrieval_time,
                        "chunks_retrieved": 0
                    }
                }
            
            # Extract chunks and apply filters
            retrieved_chunks = [
                content for content, score in results
                if score >= config.RELEVANCE_THRESHOLD
            ]
            
            # Apply safeguards
            is_safe, safety_error, cleaned_chunks = self.safeguards.apply_safeguards(
                question, 
                retrieved_chunks
            )
            
            if not is_safe:
                return {
                    "answer": self.safeguards.get_fallback_message(),
                    "retrieved_chunks": [],
                    "latency_ms": (time.perf_counter() - start_total) * 1000,
                    "metadata": {
                        "error": safety_error,
                        "model": self.model,
                        "embedding_time_ms": embedding_time,
                        "retrieval_time_ms": retrieval_time,
                        "safety_checks_passed": False
                    }
                }
            
            # Step 3: Generate answer
            start_llm = time.perf_counter()
            answer = run_rag(question)  # This uses the context internally
            llm_time = (time.perf_counter() - start_llm) * 1000
            
            context_text = "\n".join(cleaned_chunks)
            total_latency = (time.perf_counter() - start_total) * 1000
            
            return {
                "answer": answer,
                "retrieved_chunks": cleaned_chunks,
                "latency_ms": total_latency,
                "metadata": {
                    "model": self.model,
                    "embedding_time_ms": embedding_time,
                    "retrieval_time_ms": retrieval_time,
                    "llm_generation_time_ms": llm_time,
                    "chunks_retrieved": len(cleaned_chunks),
                    "context_chars": len(context_text),
                    "safety_checks_passed": True
                }
            }
        
        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)[:100]}",
                "retrieved_chunks": retrieved_chunks,
                "latency_ms": (time.perf_counter() - start_total) * 1000,
                "metadata": {
                    "error": str(e)[:100],
                    "embedding_time_ms": embedding_time,
                    "retrieval_time_ms": retrieval_time,
                    "llm_generation_time_ms": llm_time
                }
            }
    
    def get_profiling_stats(self) -> Dict[str, Any]:
        """Get profiling statistics"""
        return self.profiler.get_statistics()

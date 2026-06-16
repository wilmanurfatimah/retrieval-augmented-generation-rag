"""
Quick test script for the RAG API
Run this to verify everything works
"""
import sys
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.rag_service import RAGService


def test_rag_service():
    """Test RAG service"""
    print("\n" + "="*80)
    print("RAG SERVICE TEST")
    print("="*80)
    
    service = RAGService()
    
    # Test queries
    test_queries = [
        "What is the default chunk size?",
        "How does the RAG system work?",
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 80)
        
        result = service.query(query, top_k=5)
        
        print(f"Answer: {result['answer'][:150]}...")
        print(f"Chunks Retrieved: {result['metadata'].get('chunks_retrieved', 0)}")
        print(f"Total Latency: {result['latency_ms']:.2f}ms")
        print(f"Metadata: {result['metadata']}")
    
    print("\n" + "="*80)
    print("TEST COMPLETE - RAG SERVICE IS WORKING")
    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        test_rag_service()
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

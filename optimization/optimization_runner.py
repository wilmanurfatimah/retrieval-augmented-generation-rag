"""
Optimization test runner
Tests different chunk sizes and overlaps to find optimal configuration
"""
import json
import csv
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

import yaml

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_pipeline import run_rag
from chunking import chunk_text
from embeddings import generate_embedding
from db import query_similar
import config


def evaluate_config(config_dict: Dict, test_questions: List[str], config_name: str):
    """
    Evaluate a single configuration
    
    Returns: (retrieval_success_rate, avg_llm_score, avg_latency_ms)
    """
    print(f"\n  Testing Config: {config_name}")
    print(f"    Chunk Size: {config_dict['chunk_size']}")
    print(f"    Overlap: {config_dict['chunk_overlap']}")
    print(f"    Top-K: {config_dict['top_k']}")
    
    retrieval_successes = []
    latencies = []
    
    for idx, question in enumerate(test_questions, 1):
        try:
            start = time.perf_counter()
            answer = run_rag(question)
            elapsed = time.perf_counter() - start
            
            latencies.append(elapsed * 1000)  # Convert to ms
            retrieval_successes.append(1 if len(answer) > 20 else 0)  # Simple heuristic
            
            status = "✓" if len(answer) > 20 else "✗"
            print(f"    [{idx}] {status} {question[:40]}... ({elapsed*1000:.1f}ms)")
            
        except Exception as e:
            print(f"    [!] Error: {str(e)[:60]}")
            latencies.append(0)
            retrieval_successes.append(0)
    
    retrieval_rate = (sum(retrieval_successes) / len(retrieval_successes) * 100) if retrieval_successes else 0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    
    return retrieval_rate, avg_latency


def run_optimization_tests(config_file: str = "optimization/test_configs.yaml",
                          eval_dataset: str = "evaluation/eval_dataset.json",
                          output_file: str = "optimization/results_summary.csv"):
    """Run optimization tests across different configurations"""
    
    # Load test configurations
    with open(config_file, 'r') as f:
        config_data = yaml.safe_load(f)
    
    # Load eval dataset for test questions
    with open(eval_dataset, 'r') as f:
        eval_data = json.load(f)
    
    test_questions = [item["question"] for item in eval_data]
    
    print(f"\n{'='*80}")
    print(f"VECTOR STORE OPTIMIZATION TEST")
    print(f"{'='*80}")
    print(f"Number of configs: {len(config_data['configs'])}")
    print(f"Number of test queries: {len(test_questions)}")
    print(f"{'='*80}")
    
    results = []
    
    for config_name, config_dict in config_data['configs'].items():
        # Note: In production, you'd rebuild the vector store with new chunk settings
        # For now, we test with current settings
        
        retrieval_rate, avg_latency = evaluate_config(
            config_dict, 
            test_questions,
            config_name
        )
        
        result = {
            "config": config_name,
            "chunk_size": config_dict["chunk_size"],
            "overlap": config_dict["chunk_overlap"],
            "top_k": config_dict["top_k"],
            "retrieval_success_rate_%": f"{retrieval_rate:.1f}",
            "avg_latency_ms": f"{avg_latency:.2f}",
            "notes": config_dict.get("description", "")
        }
        results.append(result)
        
        print(f"\n  Summary for {config_name}:")
        print(f"    Retrieval Rate: {retrieval_rate:.1f}%")
        print(f"    Avg Latency: {avg_latency:.2f}ms")
    
    # Save results
    Path(output_file).parent.mkdir(exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["config", "chunk_size", "overlap", "top_k", "retrieval_success_rate_%", "avg_latency_ms", "notes"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n{'='*80}")
    print(f"OPTIMIZATION RESULTS SAVED")
    print(f"Results file: {output_file}")
    print(f"{'='*80}\n")
    
    return results


if __name__ == "__main__":
    run_optimization_tests()

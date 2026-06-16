"""
Evaluation runner for RAG pipeline
Runs test dataset through the pipeline and scores results
"""
import json
import csv
import sys
import time
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_pipeline import run_rag
import config
from openai import OpenAI

client = OpenAI(
    api_key=config.OPENROUTER_API_KEY,
    base_url=config.OPENROUTER_BASE_URL,
    default_headers={
        "HTTP-Referer": "http://localhost/",
        "X-Title": "RAG Evaluation System"
    }
)


def retrieval_success(retrieved_chunks, expected_answer):
    """Check if any retrieved chunk contains key keywords from expected answer"""
    if not retrieved_chunks:
        return False
    
    expected_keywords = expected_answer.lower().split()[:3]  # first 3 keywords
    combined_chunks = " ".join(retrieved_chunks).lower()
    
    # Check if at least 2 keywords are found
    found_keywords = sum(1 for keyword in expected_keywords if keyword in combined_chunks)
    return found_keywords >= 2


def score_llm_answer(question, expected_answer, generated_answer):
    """Ask LLM to rate the answer quality (1-5)"""
    scoring_prompt = f"""Score the correctness of this answer from 1-5, where:
1 = Completely wrong or irrelevant
2 = Mostly wrong with some correct elements
3 = Partially correct but missing key information
4 = Mostly correct with minor issues
5 = Completely correct and comprehensive

Question: {question}
Expected answer: {expected_answer}
Generated answer: {generated_answer}

Respond with ONLY a single number (1-5) and brief reasoning in one sentence."""

    try:
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "user", "content": scoring_prompt}
            ],
            max_tokens=50,
            temperature=0.5
        )
        
        response_text = response.choices[0].message.content.strip()
        # Extract first digit
        score = int(response_text[0]) if response_text[0].isdigit() else 3
        return min(5, max(1, score))  # Clamp between 1-5
    except Exception as e:
        print(f"Error scoring answer: {e}")
        return 3  # Default to neutral score


def run_evaluation(eval_file="evaluation/eval_dataset.json", output_file="evaluation/results.csv"):
    """Run full evaluation pipeline"""
    
    # Load eval dataset
    with open(eval_file, 'r') as f:
        eval_data = json.load(f)
    
    results = []
    retrieval_scores = []
    llm_scores = []
    
    print(f"\n{'='*80}")
    print(f"RAG EVALUATION PIPELINE")
    print(f"{'='*80}")
    print(f"Running {len(eval_data)} test cases...\n")
    
    for idx, test_case in enumerate(eval_data, 1):
        question = test_case["question"]
        expected_answer = test_case["expected_answer"]
        
        print(f"[{idx}/{len(eval_data)}] Testing: {question[:60]}...")
        
        # Run RAG pipeline
        start_time = time.perf_counter()
        generated_answer, retrieved_chunks = run_rag(question, return_chunks=True)
        elapsed = time.perf_counter() - start_time
        
        # Evaluate retrieval
        retrieval_ok = retrieval_success(retrieved_chunks, expected_answer)
        retrieval_scores.append(1 if retrieval_ok else 0)
        
        # Score LLM answer
        llm_score = score_llm_answer(question, expected_answer, generated_answer)
        llm_scores.append(llm_score)
        
        result = {
            "question": question,
            "expected_answer": expected_answer,
            "generated_answer": generated_answer,
            "retrieval_success": "Yes" if retrieval_ok else "No",
            "llm_score": llm_score,
            "latency_ms": elapsed * 1000,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        results.append(result)
        
        print(f"  ✓ Retrieval: {'✓' if retrieval_ok else '✗'} | LLM Score: {llm_score}/5 | Time: {elapsed*1000:.2f}ms\n")
    
    # Save results to CSV
    Path(output_file).parent.mkdir(exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["question", "expected_answer", "generated_answer", "retrieval_success", "llm_score", "latency_ms", "timestamp"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    
    # Print summary
    retrieval_success_rate = (sum(retrieval_scores) / len(retrieval_scores) * 100) if retrieval_scores else 0
    avg_llm_score = sum(llm_scores) / len(llm_scores) if llm_scores else 0
    
    print(f"\n{'='*80}")
    print(f"EVALUATION SUMMARY")
    print(f"{'='*80}")
    print(f"Total Tests: {len(eval_data)}")
    print(f"Retrieval Success Rate: {retrieval_success_rate:.1f}%")
    print(f"Average LLM Score: {avg_llm_score:.2f}/5.0")
    print(f"Results saved to: {output_file}")
    print(f"{'='*80}\n")
    
    return results


if __name__ == "__main__":
    run_evaluation()

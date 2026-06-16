"""
Latency profiling module
Measures timing for different RAG pipeline stages
"""
import json
import time
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ProfileData:
    """Profile data for a single query"""
    timestamp: str
    question: str
    embedding_time_ms: float
    retrieval_time_ms: float
    llm_generation_time_ms: float
    total_latency_ms: float
    context_size_chars: int
    answer_length_chars: int
    model: str


class LatencyProfiler:
    """Measures and logs latency metrics"""
    
    def __init__(self, log_file: str = "profiling/profiling_logs.jsonl"):
        self.log_file = log_file
        Path(self.log_file).parent.mkdir(exist_ok=True)
    
    def log_profile(self, profile_data: ProfileData):
        """Log profile data to JSONL file"""
        with open(self.log_file, 'a', encoding='utf-8') as f:
            json.dump(asdict(profile_data), f)
            f.write('\n')
    
    def get_statistics(self) -> Dict[str, Any]:
        """Calculate statistics from profiling logs"""
        if not Path(self.log_file).exists():
            return {}
        
        profiles = []
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    profiles.append(json.loads(line))
        
        if not profiles:
            return {}
        
        total_latencies = [p['total_latency_ms'] for p in profiles]
        embedding_times = [p['embedding_time_ms'] for p in profiles]
        retrieval_times = [p['retrieval_time_ms'] for p in profiles]
        llm_times = [p['llm_generation_time_ms'] for p in profiles]
        
        def calc_stats(values):
            if not values:
                return {}
            return {
                'min_ms': min(values),
                'max_ms': max(values),
                'avg_ms': sum(values) / len(values),
                'total_ms': sum(values)
            }
        
        return {
            'total_queries': len(profiles),
            'total_latency': calc_stats(total_latencies),
            'embedding': calc_stats(embedding_times),
            'retrieval': calc_stats(retrieval_times),
            'llm_generation': calc_stats(llm_times),
            'log_file': self.log_file
        }
    
    def print_statistics(self):
        """Print profiling statistics"""
        stats = self.get_statistics()
        
        if not stats:
            print("No profiling data available")
            return
        
        print(f"\n{'='*80}")
        print(f"LATENCY PROFILING STATISTICS")
        print(f"{'='*80}")
        print(f"Total Queries: {stats['total_queries']}")
        
        for stage, stage_stats in stats.items():
            if stage in ['total_queries', 'log_file']:
                continue
            
            if isinstance(stage_stats, dict) and stage_stats:
                stage_name = stage.replace('_', ' ').title()
                print(f"\n{stage_name}:")
                print(f"  Min:  {stage_stats.get('min_ms', 0):.2f}ms")
                print(f"  Max:  {stage_stats.get('max_ms', 0):.2f}ms")
                print(f"  Avg:  {stage_stats.get('avg_ms', 0):.2f}ms")
                print(f"  Total: {stage_stats.get('total_ms', 0):.2f}ms")
        
        print(f"\n{'='*80}\n")


# Singleton instance
_profiler = None

def get_profiler(log_file: str = "profiling/profiling_logs.jsonl") -> LatencyProfiler:
    """Get or create profiler instance"""
    global _profiler
    if _profiler is None:
        _profiler = LatencyProfiler(log_file)
    return _profiler


class ProfilerContext:
    """Context manager for profiling a query"""
    
    def __init__(self, question: str, context_size: int = 0, model: str = ""):
        self.question = question
        self.context_size = context_size
        self.model = model
        self.embedding_time = 0
        self.retrieval_time = 0
        self.llm_generation_time = 0
        self.answer_length = 0
        self.start_time = 0
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        total_time = (time.perf_counter() - self.start_time) * 1000  # Convert to ms
        
        profile = ProfileData(
            timestamp=datetime.now().isoformat(),
            question=self.question,
            embedding_time_ms=self.embedding_time,
            retrieval_time_ms=self.retrieval_time,
            llm_generation_time_ms=self.llm_generation_time,
            total_latency_ms=total_time,
            context_size_chars=self.context_size,
            answer_length_chars=self.answer_length,
            model=self.model
        )
        
        get_profiler().log_profile(profile)

"""
Benchmark Script - Performance comparison and testing
"""
from hybrid_query import HybridQuerySystem
import time
import os
import statistics

def benchmark_queries(query_system, queries):
    """Run benchmark on a set of queries"""
    results = []
    
    for query_text, expected_mode in queries:
        start = time.time()
        response = query_system.query(query_text, top_k=5)
        end = time.time()
        
        results.append({
            "query": query_text,
            "expected_mode": expected_mode,
            "actual_mode": response['mode'],
            "latency_ms": (end - start) * 1000,
            "num_results": len(response['results']),
            "top_score": response['results'][0]['score'] if response['results'] else 0
        })
    
    return results

def print_benchmark_results(results):
    """Print formatted benchmark results"""
    print("\n" + "=" * 100)
    print("BENCHMARK RESULTS")
    print("=" * 100)
    
    # Group by mode
    hash_queries = [r for r in results if r['actual_mode'] == 'hash']
    semantic_queries = [r for r in results if r['actual_mode'] == 'semantic']
    
    print(f"\n📊 SUMMARY:")
    print(f"   Total Queries: {len(results)}")
    print(f"   Hash Mode: {len(hash_queries)} ({len(hash_queries)/len(results)*100:.1f}%)")
    print(f"   Semantic Mode: {len(semantic_queries)} ({len(semantic_queries)/len(results)*100:.1f}%)")
    
    # Performance metrics
    all_latencies = [r['latency_ms'] for r in results]
    hash_latencies = [r['latency_ms'] for r in hash_queries] if hash_queries else [0]
    semantic_latencies = [r['latency_ms'] for r in semantic_queries] if semantic_queries else [0]
    
    print(f"\n⚡ PERFORMANCE:")
    print(f"   Overall Average: {statistics.mean(all_latencies):.2f}ms")
    print(f"   Hash Average: {statistics.mean(hash_latencies):.2f}ms")
    print(f"   Semantic Average: {statistics.mean(semantic_latencies):.2f}ms")
    print(f"   Speed Improvement: {(statistics.mean(semantic_latencies) / max(statistics.mean(hash_latencies), 0.001)):.1f}x faster")
    
    # Detailed results
    print(f"\n📋 DETAILED RESULTS:")
    print("-" * 100)
    print(f"{'Query':<50} {'Mode':<10} {'Latency':<12} {'Results':<10} {'Score':<10}")
    print("-" * 100)
    
    for r in results:
        mode_indicator = "✓" if r['expected_mode'] == r['actual_mode'] else "✗"
        print(f"{r['query'][:47]:<50} {r['actual_mode']:<10} {r['latency_ms']:>8.2f}ms   {r['num_results']:<10} {r['top_score']:.3f}")
    
    print("-" * 100)

def main():
    print("\n" + "=" * 100)
    print("ADVANCED GRAPH MEMORY SYSTEM - PERFORMANCE BENCHMARK")
    print("=" * 100)
    
    # Initialize system
    print("\nInitializing system...")
    query_system = HybridQuerySystem()
    
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    knowledge_files = [
        os.path.join(data_dir, "computer_science.json"),
        os.path.join(data_dir, "healthcare.json"),
        os.path.join(data_dir, "education.json")
    ]
    
    query_system.load_knowledge_base(knowledge_files)
    
    # Define test queries
    test_queries = [
        # Exact matches (should use hash)
        ("Hash table is a data structure that implements an associative array", "hash"),
        ("Hashing is the process of mapping data to fixed-size values using a hash function", "hash"),
        ("The heart is a muscular organ that pumps blood throughout the body", "hash"),
        ("Learning is the acquisition of knowledge or skills through experience", "hash"),
        
        # Semantic queries (should use semantic search)
        ("How do I store data efficiently?", "semantic"),
        ("What helps with fast lookup?", "semantic"),
        ("How does the cardiovascular system work?", "semantic"),
        ("What are teaching methods?", "semantic"),
        ("How do databases improve performance?", "semantic"),
        ("What is good for heart health?", "semantic"),
        
        # Cross-domain queries
        ("graph", "semantic"),
        ("network", "semantic"),
        ("system", "semantic"),
        ("learning", "semantic"),
    ]
    
    print(f"\n🧪 Running {len(test_queries)} test queries...")
    print("   (This may take a moment for semantic search initialization)")
    
    results = benchmark_queries(query_system, test_queries)
    
    print_benchmark_results(results)
    
    # System statistics
    stats = query_system.get_statistics()
    print(f"\n📈 SYSTEM STATISTICS:")
    print(f"   Knowledge Graph:")
    print(f"      Entities: {stats['knowledge_graph']['num_entities']}")
    print(f"      Relationships: {stats['knowledge_graph']['num_relationships']}")
    print(f"      Relationship Types: {stats['knowledge_graph']['relationship_types']}")
    print(f"   Hash Engine:")
    print(f"      Indexed Entities: {stats['hash_engine']['indexed_entities']}")
    print(f"      Unique Hashes: {stats['hash_engine']['unique_hashes']}")
    print(f"      Collisions: {stats['hash_engine']['collisions']}")
    print(f"      Hit Rate: {stats['hash_engine']['hit_rate']}")
    
    print("\n" + "=" * 100)
    print("✅ BENCHMARK COMPLETE!")
    print("=" * 100 + "\n")

if __name__ == "__main__":
    main()

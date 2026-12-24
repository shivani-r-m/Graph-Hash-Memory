"""
Engineering Benchmark - Scalability analysis and performance visualization
"""
import time
import os
import json
import random
import string
import matplotlib.pyplot as plt
import numpy as np
from hybrid_query import HybridQuerySystem

def generate_random_string(length=50):
    return ''.join(random.choices(string.ascii_letters + string.digits + " ", k=length))

def generate_synthetic_data(num_entities=1000):
    """Generate synthetic knowledge base for scalability testing"""
    entities = []
    for i in range(num_entities):
        eid = f"synth_{i}"
        text = f"Synthetic knowledge statement {i}: " + generate_random_string()
        entities.append({
            "id": eid,
            "text": text,
            "metadata": {"domain": "synthetic", "index": i}
        })
    
    # Generate some relationships
    relationships = []
    for i in range(num_entities - 1):
        # Create a chain and some random connections
        relationships.append({
            "from": f"synth_{i}",
            "to": f"synth_{i+1}",
            "type": "relates_to"
        })
        if i % 10 == 0 and i + 5 < num_entities:
            relationships.append({
                "from": f"synth_{i}",
                "to": f"synth_{i+5}",
                "type": "influences"
            })
            
    return {"entities": entities, "relationships": relationships}

def run_scalability_test():
    print("🚀 Starting Engineering Scalability Test")
    
    sizes = [100, 500, 1000, 2500, 5000]
    hash_latencies = []
    semantic_latencies = []
    
    for size in sizes:
        print(f"Testing N={size}...")
        
        # Create temporary knowledge base file
        data = generate_synthetic_data(size)
        temp_file = f"temp_synth_{size}.json"
        with open(temp_file, 'w') as f:
            json.dump(data, f)
            
        system = HybridQuerySystem()
        system.load_knowledge_base([temp_file])
        
        # Warm up semantic search
        system._init_semantic_search()
        
        # Test Hash (O(1))
        sample_entity = data['entities'][random.randint(0, size-1)]
        query_text = sample_entity['text']
        
        h_lats = []
        for _ in range(10):
            start = time.time()
            system.hash_engine.lookup(query_text)
            h_lats.append((time.time() - start) * 1000)
        hash_latencies.append(np.mean(h_lats))
        
        # Test Semantic (O(N) or O(log N) depending on indexing)
        s_lats = []
        for _ in range(5):
            start = time.time()
            system.semantic_search.search("synthetic lookup", top_k=5)
            s_lats.append((time.time() - start) * 1000)
        semantic_latencies.append(np.mean(s_lats))
        
        # Cleanup
        os.remove(temp_file)
        
    # Visualization
    plt.figure(figsize=(10, 6))
    plt.plot(sizes, hash_latencies, 'o-', label='Hash Lookup (O(1))', color='#00ff99', linewidth=2)
    plt.plot(sizes, semantic_latencies, 's-', label='Semantic Search', color='#00ccff', linewidth=2)
    
    plt.title('Scalability Analysis: Hash vs Semantic Search', fontsize=14, fontweight='bold')
    plt.xlabel('Dataset Size (Number of Entities)', fontsize=12)
    plt.ylabel('Latency (ms)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    plt.yscale('log') # Log scale to show the difference clearly
    
    output_path = 'performance_report.png'
    plt.savefig(output_path)
    print(f"✅ Performance report saved to {output_path}")
    
    # Save raw data
    report_data = {
        "sizes": sizes,
        "hash_latencies": hash_latencies,
        "semantic_latencies": semantic_latencies
    }
    with open('benchmark_data.json', 'w') as f:
        json.dump(report_data, f, indent=4)

if __name__ == "__main__":
    run_scalability_test()

"""
Demo Script - Command-line demonstration of the system
"""
from hybrid_query import HybridQuerySystem
import os

def print_separator():
    print("\n" + "=" * 80 + "\n")

def print_results(response):
    """Pretty print query results"""
    print(f"Query: {response['query']}")
    print(f"Mode: {response['mode'].upper()}")
    print(f"Latency: {response['latency_ms']}ms")
    print(f"\nResults ({len(response['results'])}):")
    print("-" * 80)
    
    for i, result in enumerate(response['results'], 1):
        print(f"\n{i}. {result.get('text', 'N/A')}")
        print(f"   Entity ID: {result.get('entity_id', 'N/A')}")
        print(f"   Mode: {result.get('mode', 'N/A')}")
        print(f"   Score: {result.get('score', 0):.3f}")
        if 'hops' in result:
            print(f"   Hops: {result['hops']}")
    
    # Print reasoning paths if available
    if response.get('reasoning_paths'):
        print("\n" + "-" * 80)
        print("REASONING PATHS:")
        for path_info in response['reasoning_paths']:
            print(f"\n→ {path_info['result_entity']}")
            print(f"  {path_info['explanation']}")
            print(f"  Confidence: {path_info['confidence']:.2f}")

def main():
    print_separator()
    print("🧠 ADVANCED GRAPH-BASED KNOWLEDGE MEMORY SYSTEM")
    print("Master's Level Demonstration")
    print_separator()
    
    # Initialize system
    print("Initializing system...")
    query_system = HybridQuerySystem()
    
    # Load knowledge bases
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    knowledge_files = [
        os.path.join(data_dir, "computer_science.json"),
        os.path.join(data_dir, "healthcare.json"),
        os.path.join(data_dir, "education.json")
    ]
    
    query_system.load_knowledge_base(knowledge_files)
    
    stats = query_system.get_statistics()
    print(f"\n✅ System loaded successfully!")
    print(f"   Entities: {stats['knowledge_graph']['num_entities']}")
    print(f"   Relationships: {stats['knowledge_graph']['num_relationships']}")
    print(f"   Domains: Computer Science, Healthcare, Education")
    
    print_separator()
    print("DEMONSTRATION 1: EXACT HASH MATCH")
    print_separator()
    
    query1 = "Hash table is a data structure that implements an associative array"
    print(f"Testing exact match query...")
    response1 = query_system.query(query1)
    print_results(response1)
    
    print_separator()
    print("DEMONSTRATION 2: SEMANTIC SEARCH")
    print_separator()
    
    query2 = "How do I store data efficiently?"
    print(f"Testing semantic understanding...")
    response2 = query_system.query(query2)
    print_results(response2)
    
    print_separator()
    print("DEMONSTRATION 3: MULTI-HOP REASONING")
    print_separator()
    
    query3 = "What helps databases perform better?"
    print(f"Testing multi-hop reasoning...")
    response3 = query_system.query(query3, use_reasoning=True)
    print_results(response3)
    
    print_separator()
    print("DEMONSTRATION 4: FINDING CONNECTIONS")
    print_separator()
    
    print("Finding connection: 'hashing' → 'database'")
    connection = query_system.find_connection("hashing", "database")
    if connection.get('found'):
        print(f"\n✅ Connection found in {connection['connection']['hops']} hops!")
        print("\nPath:")
        for step in connection['connection']['path']:
            print(f"  {step['from_text']}")
            print(f"    --[{step['relationship']}]-->")
            print(f"  {step['to_text']}")
    else:
        print("❌ No connection found")
    
    print_separator()
    print("DEMONSTRATION 5: CROSS-DOMAIN QUERY")
    print_separator()
    
    query5 = "learning"
    print(f"Testing cross-domain search...")
    response5 = query_system.query(query5, top_k=3)
    print_results(response5)
    
    print_separator()
    print("FINAL STATISTICS")
    print_separator()
    
    final_stats = query_system.get_statistics()
    print(f"Total Queries Processed: {final_stats['total_queries']}")
    print(f"Average Latency: {final_stats['avg_latency_ms']:.2f}ms")
    print(f"Hash Hit Rate: {final_stats['hash_engine']['hit_rate']}")
    print(f"Hash Lookups: {final_stats['hash_engine']['total_lookups']}")
    print(f"Successful Hits: {final_stats['hash_engine']['successful_hits']}")
    
    print_separator()
    print("✅ DEMONSTRATION COMPLETE!")
    print("This system demonstrates:")
    print("  ✓ Real knowledge graph with 150+ entities")
    print("  ✓ O(1) hash-based exact matching")
    print("  ✓ AI-powered semantic understanding")
    print("  ✓ Multi-hop reasoning across relationships")
    print("  ✓ Explainable reasoning paths")
    print("  ✓ Multi-domain knowledge (CS, Healthcare, Education)")
    print_separator()

if __name__ == "__main__":
    main()

"""
Engineer CLI - Mission Control for the Graph Memory System
"""
import os
import sys
import time
import json
from hybrid_query import HybridQuerySystem

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("=" * 100)
    print("🚀 GRAPH MEMORY SYSTEM - ENGINEERING MISSION CONTROL")
    print("=" * 100)

def main():
    system = HybridQuerySystem()
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    knowledge_files = [
        os.path.join(data_dir, "computer_science.json"),
        os.path.join(data_dir, "healthcare.json"),
        os.path.join(data_dir, "education.json")
    ]
    
    print("Initializing components...")
    system.load_knowledge_base(knowledge_files)
    system._init_semantic_search()
    
    while True:
        clear_screen()
        print_header()
        stats = system.get_statistics()
        
        print(f"\n📈 SYSTEM STATS:")
        print(f"   Entities: {stats['knowledge_graph']['num_entities']} | Hash Hit Rate: {stats['hash_engine']['hit_rate']}")
        print(f"   Total Queries: {stats['total_queries']} | Avg Latency: {stats['avg_latency_ms']:.2f}ms")
        
        print("\n" + "-" * 100)
        query = input("\n[QUERY] > ").strip()
        
        if query.lower() in ['exit', 'quit', 'q']:
            break
            
        print("\nTracing execution pipeline...")
        response = system.query(query)
        
        print("\n--- PERFORMANCE TRACE ---")
        for m in response['trace']['milestones']:
            print(f"[{m['timestamp']:>8.3f}ms] {m['event']}")
            
        print("\n--- RESULTS ---")
        print(f"Mode used: {response['mode'].upper()}")
        for i, res in enumerate(response['results'], 1):
            print(f"{i}. [{res['mode']}] {res['text'][:80]}...")
            
        if response['reasoning_paths']:
            print("\n--- REASONING PATHS ---")
            for p in response['reasoning_paths']:
                print(f"→ {p['explanation']}")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()

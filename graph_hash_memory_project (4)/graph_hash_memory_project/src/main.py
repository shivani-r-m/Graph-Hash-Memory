# src/main.py
import time
from .semantic_search import build_embeddings, semantic_search
from .query_engine import hybrid_retrieve

# Example nodes (replace with your ingested dataset later)
NODES = [
    {"cid": "n1", "text": "Graph theory is used in computer networks."},
    {"cid": "n2", "text": "Hashing enables fast lookup of information."},
    {"cid": "n3", "text": "Routing can be modeled as shortest paths on graphs."},
]

def run_performance(query="What improves fast lookup?"):
    # Baseline: pure semantic search
    nodes_sem = [dict(n) for n in NODES]
    build_embeddings(nodes_sem)
    t0 = time.time()
    sem_results = semantic_search(query, nodes_sem, top_k=3)
    t1 = time.time()
    sem_latency = (t1 - t0) * 1000

    # Hybrid retrieval
    nodes_hyb = [dict(n) for n in NODES]
    t2 = time.time()
    hyb_results = hybrid_retrieve(query, nodes_hyb, top_k=3)
    t3 = time.time()
    hyb_latency = (t3 - t2) * 1000

    improvement = ((sem_latency - hyb_latency) / sem_latency * 100) if sem_latency > 0 else 0

    print("\n=== Performance Comparison (ms) ===")
    print(f"- Semantic only: {sem_latency:.2f} ms")
    print(f"- Hybrid (hash+semantic): {hyb_latency:.2f} ms")
    print(f"- Latency improvement: {improvement:.2f}%")

    print("\n=== Top Retrieved (Hybrid) ===")
    if hyb_results:
        top = hyb_results[0]
        print(f'Query: {query}')
        print(f'Node: {top["cid"]}')
        print(f'Retrieved: "{top["text"]}"')
        print(f'Score: {top["score"]:.2f}')
    else:
        print("No result.")

if __name__ == "__main__":
    run_performance()
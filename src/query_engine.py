# src/query_engine.py
import json


from .hash_index import text_hash
from .semantic_search import build_embeddings, semantic_search

def load_hash_index(path="hash_index.json"):
    """Load hash index from JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def hybrid_retrieve(query: str, nodes, top_k=5):
    """Hybrid retrieval: exact hash match first, fallback to semantic search."""
    idx = load_hash_index()
    q_hash = text_hash(query)


    # Exact hit via hash
    if q_hash in idx:
        cid = idx[q_hash]
        exact = next((n for n in nodes if n["cid"] == cid), None)
        if exact:
            return [{"mode": "hash", "cid": exact["cid"], "text": exact["text"], "score": 1.0}]

    # Fallback to semantic search
    build_embeddings(nodes)
    results = semantic_search(query, nodes, top_k=top_k)
    return [{"mode": "semantic", "cid": n["cid"], "text": n["text"], "score": float(s)} for n, s in results]

if __name__ == "__main__":
    # Example nodes (replace with your ingested data later)
    nodes = [
        {"cid": "n1", "text": "Graph theory is used in computer networks."},
        {"cid": "n2", "text": "Hashing enables fast lookup of information."},
        {"cid": "n3", "text": "Routing can be modeled as shortest paths on graphs."},
    ]
    results = hybrid_retrieve("What improves fast lookup?", nodes, top_k=3)
    for r in results:
        print(f"[{r['mode']}] cid={r['cid']} | score={r['score']:.4f} | {r['text']}")
# src/semantic_search.py
from sentence_transformers import SentenceTransformer, util

# Load pre-trained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

def build_embeddings(nodes):
    """Add embeddings to each node."""
    for n in nodes:
        n["emb"] = model.encode(n["text"], convert_to_tensor=True)
    return nodes

def semantic_search(query: str, nodes, top_k=5):
    """Return top-k nodes ranked by cosine similarity."""
    q_emb = model.encode(query, convert_to_tensor=True)
    scored = []
    for n in nodes:
        score = util.cos_sim(q_emb, n["emb"]).item()
        scored.append((n, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]

if __name__ == "__main__":
    # Example nodes (replace with your ingested data later)
    nodes = [
        {"cid": "n1", "text": "Graph theory is used in computer networks."},
        {"cid": "n2", "text": "Hashing enables fast lookup of information."},
        {"cid": "n3", "text": "Routing can be modeled as shortest paths on graphs."},
    ]
    build_embeddings(nodes)
    results = semantic_search("What improves fast lookup?", nodes, top_k=3)
    for n, s in results:
        print(f"{n['cid']}: {n['text']} | score={s:.4f}")
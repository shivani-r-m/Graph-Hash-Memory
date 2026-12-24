from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")
_graph = []

def add_node(node):
    # Add embedding attribute dynamically
    node.embedding = model.encode(node.text, convert_to_tensor=True)
    _graph.append(node)

def retrieve(query: str, top_k: int = 5, min_score: float = 0.3):
    q_emb = model.encode(query, convert_to_tensor=True)
    scored = [(node, util.cos_sim(q_emb, node.embedding).item()) for node in _graph]
    scored.sort(key=lambda x: x[1], reverse=True)
    # filter by threshold and take top_k
    return [n for n, s in scored if s >= min_score][:top_k]
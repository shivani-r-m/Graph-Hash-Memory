import numpy as np
from sentence_transformers import SentenceTransformer, util

class SemanticAnalogyEngine:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.embeddings = None
        self.nodes = []

    def load_nodes(self, nodes):
        """
        Load nodes and precompute embeddings.
        nodes: List of dicts with 'text' and 'cid' keys.
        """
        self.nodes = nodes
        texts = [n['text'] for n in nodes]
        self.embeddings = self.model.encode(texts, convert_to_tensor=False)

    def find_analogy(self, a, b, c, top_k=3):
        """
        Solves: A is to B as C is to ?
        Formula: D = C + (B - A)
        """
        if self.embeddings is None:
            return []

        # Encode queries
        vec_a = self.model.encode(a)
        vec_b = self.model.encode(b)
        vec_c = self.model.encode(c)

        # Calculate target vector D
        vec_d = vec_c + (vec_b - vec_a)

        # Calculate cosine similarities
        scores = util.cos_sim(vec_d, self.embeddings)[0]
        
        # Get top k results
        # We need to filter out A, B, and C from the results if they exist in the candidates to avoid trivial matches
        top_results = np.argsort(scores)[-top_k:][::-1]
        
        results = []
        for idx in top_results:
            node = self.nodes[idx]
            score = scores[idx].item()
            results.append({
                "cid": node.get("cid"),
                "text": node.get("text"),
                "score": score
            })
            
        return results

# Singleton instance
analogy_engine = SemanticAnalogyEngine()

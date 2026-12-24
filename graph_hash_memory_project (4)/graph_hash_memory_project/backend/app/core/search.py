from sentence_transformers import SentenceTransformer, util
from app.core.config import config
import torch

class SemanticSearch:
    def __init__(self):
        self.model = SentenceTransformer(config.MODEL_NAME)
        self.embeddings = None
        self.nodes = []

    def load_nodes(self, nodes):
        """
        Load nodes and compute embeddings.
        nodes: List of dicts with 'text' and 'cid'.
        """
        self.nodes = nodes
        texts = [n['text'] for n in nodes]
        if texts:
            self.embeddings = self.model.encode(texts, convert_to_tensor=True)
        else:
            self.embeddings = None

    def search(self, query: str, top_k: int = 5):
        if self.embeddings is None:
            return []

        query_embedding = self.model.encode(query, convert_to_tensor=True)
        cos_scores = util.cos_sim(query_embedding, self.embeddings)[0]
        
        # Get top k results
        top_results = torch.topk(cos_scores, k=min(top_k, len(cos_scores)))
        
        results = []
        for score, idx in zip(top_results.values, top_results.indices):
            node = self.nodes[idx]
            results.append({
                "mode": "semantic",
                "cid": node['cid'],
                "text": node['text'],
                "score": float(score),
                "wiki_url": node.get('wiki_url', None),
                "type": node.get('type', 'concept')
            })
            
        return results

search_engine = SemanticSearch()

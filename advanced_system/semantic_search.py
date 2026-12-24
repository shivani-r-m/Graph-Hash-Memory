"""
Semantic Search - AI-powered understanding using embeddings
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict
import warnings
warnings.filterwarnings('ignore')

class SemanticSearch:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        print(f"Loading semantic model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.entity_embeddings = {}
        self.entity_data = {}
        
    def index_entity(self, entity_id: str, text: str, metadata: dict = None):
        """Create embedding for an entity"""
        embedding = self.model.encode(text, convert_to_numpy=True)
        self.entity_embeddings[entity_id] = embedding
        self.entity_data[entity_id] = {
            "text": text,
            "metadata": metadata or {}
        }
    
    def batch_index(self, entities: List[Dict]):
        """Index multiple entities efficiently"""
        texts = [e['text'] for e in entities]
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        
        for i, entity in enumerate(entities):
            entity_id = entity['id']
            self.entity_embeddings[entity_id] = embeddings[i]
            self.entity_data[entity_id] = {
                "text": entity['text'],
                "metadata": entity.get('metadata', {})
            }
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Semantic search using cosine similarity"""
        if not self.entity_embeddings:
            return []
        
        # Encode query
        query_embedding = self.model.encode(query, convert_to_numpy=True)
        
        # Calculate similarities
        similarities = []
        for entity_id, entity_embedding in self.entity_embeddings.items():
            similarity = self._cosine_similarity(query_embedding, entity_embedding)
            similarities.append((entity_id, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top results
        results = []
        for entity_id, score in similarities[:top_k]:
            results.append({
                "entity_id": entity_id,
                "mode": "semantic",
                "score": float(score),
                **self.entity_data[entity_id]
            })
        
        return results
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        return dot_product / (norm1 * norm2) if norm1 > 0 and norm2 > 0 else 0.0

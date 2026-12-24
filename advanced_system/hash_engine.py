"""
Hash Engine - O(1) exact match retrieval system
"""
import hashlib
import json
from typing import Optional, Dict, List

class HashEngine:
    def __init__(self):
        self.hash_index = {}  # hash -> entity_id
        self.entity_data = {}  # entity_id -> full data
        self.collision_count = 0
        self.lookup_count = 0
        self.hit_count = 0
        
    def _compute_hash(self, text: str) -> str:
        """Compute SHA-256 hash of text"""
        normalized = text.lower().strip()
        return hashlib.sha256(normalized.encode()).hexdigest()
    
    def index_entity(self, entity_id: str, text: str, metadata: dict = None):
        """Index an entity for hash-based retrieval"""
        text_hash = self._compute_hash(text)
        
        # Handle collisions
        if text_hash in self.hash_index and self.hash_index[text_hash] != entity_id:
            self.collision_count += 1
            # Use chaining for collision handling
            if not isinstance(self.hash_index[text_hash], list):
                self.hash_index[text_hash] = [self.hash_index[text_hash]]
            if entity_id not in self.hash_index[text_hash]:
                self.hash_index[text_hash].append(entity_id)
        else:
            self.hash_index[text_hash] = entity_id
        
        # Store entity data
        self.entity_data[entity_id] = {
            "text": text,
            "hash": text_hash,
            "metadata": metadata or {}
        }
    
    def lookup(self, query: str) -> Optional[Dict]:
        """O(1) hash lookup for exact match"""
        self.lookup_count += 1
        query_hash = self._compute_hash(query)
        
        if query_hash in self.hash_index:
            self.hit_count += 1
            entity_id = self.hash_index[query_hash]
            
            # Handle collision chains
            if isinstance(entity_id, list):
                entity_id = entity_id[0]  # Return first match
            
            if entity_id in self.entity_data:
                return {
                    "entity_id": entity_id,
                    "mode": "hash",
                    "score": 1.0,
                    **self.entity_data[entity_id]
                }
        
        return None
    
    def batch_index(self, entities: List[Dict]):
        """Index multiple entities at once"""
        for entity in entities:
            self.index_entity(
                entity.get('id'),
                entity.get('text'),
                entity.get('metadata')
            )
    
    def get_stats(self) -> Dict:
        """Get hash engine statistics"""
        hit_rate = (self.hit_count / self.lookup_count * 100) if self.lookup_count > 0 else 0
        return {
            "indexed_entities": len(self.entity_data),
            "unique_hashes": len(self.hash_index),
            "collisions": self.collision_count,
            "total_lookups": self.lookup_count,
            "successful_hits": self.hit_count,
            "hit_rate": f"{hit_rate:.2f}%"
        }
    
    def export_index(self, filepath: str):
        """Export hash index to file"""
        data = {
            "hash_index": {
                h: (ids if isinstance(ids, list) else [ids])
                for h, ids in self.hash_index.items()
            },
            "entity_data": self.entity_data,
            "stats": {
                "collision_count": self.collision_count,
                "lookup_count": self.lookup_count,
                "hit_count": self.hit_count
            }
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def import_index(self, filepath: str):
        """Import hash index from file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        self.hash_index = {
            h: (ids[0] if len(ids) == 1 else ids)
            for h, ids in data.get('hash_index', {}).items()
        }
        self.entity_data = data.get('entity_data', {})
        stats = data.get('stats', {})
        self.collision_count = stats.get('collision_count', 0)
        self.lookup_count = stats.get('lookup_count', 0)
        self.hit_count = stats.get('hit_count', 0)

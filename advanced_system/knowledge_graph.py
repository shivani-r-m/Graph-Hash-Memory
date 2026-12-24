"""
Knowledge Graph Manager - Core graph structure and operations
"""
import networkx as nx
import json
import hashlib
from typing import List, Dict, Tuple, Optional

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.entity_index = {}  # entity_id -> node data
        self.relationship_types = set()
        
    def add_entity(self, entity_id: str, text: str, entity_type: str = "concept", metadata: dict = None):
        """Add an entity node to the graph"""
        self.graph.add_node(
            entity_id,
            text=text,
            type=entity_type,
            metadata=metadata or {}
        )
        self.entity_index[entity_id] = {
            "text": text,
            "type": entity_type,
            "metadata": metadata or {}
        }
        
    def add_relationship(self, source: str, target: str, rel_type: str, weight: float = 1.0):
        """Add a relationship edge between entities"""
        self.graph.add_edge(source, target, relationship=rel_type, weight=weight)
        self.relationship_types.add(rel_type)
        
    def get_entity(self, entity_id: str) -> Optional[Dict]:
        """Get entity data"""
        if entity_id in self.graph:
            return self.graph.nodes[entity_id]
        return None
    
    def get_neighbors(self, entity_id: str, rel_type: Optional[str] = None) -> List[Tuple[str, str, Dict]]:
        """Get neighboring entities with relationship info"""
        neighbors = []
        if entity_id not in self.graph:
            return neighbors
            
        for neighbor in self.graph.neighbors(entity_id):
            edge_data = self.graph.edges[entity_id, neighbor]
            if rel_type is None or edge_data.get('relationship') == rel_type:
                neighbors.append((
                    neighbor,
                    edge_data.get('relationship'),
                    self.graph.nodes[neighbor]
                ))
        return neighbors
    
    def find_path(self, start: str, end: str, max_hops: int = 3) -> Optional[List[str]]:
        """Find shortest path between two entities"""
        try:
            if start in self.graph and end in self.graph:
                path = nx.shortest_path(self.graph, start, end)
                if len(path) <= max_hops + 1:
                    return path
        except nx.NetworkXNoPath:
            pass
        return None
    
    def get_subgraph(self, entity_id: str, depth: int = 2) -> nx.DiGraph:
        """Get subgraph around an entity"""
        if entity_id not in self.graph:
            return nx.DiGraph()
            
        nodes = {entity_id}
        current_level = {entity_id}
        
        for _ in range(depth):
            next_level = set()
            for node in current_level:
                next_level.update(self.graph.neighbors(node))
                next_level.update(self.graph.predecessors(node))
            nodes.update(next_level)
            current_level = next_level
            
        return self.graph.subgraph(nodes).copy()
    
    def search_entities(self, query: str, limit: int = 10) -> List[Tuple[str, Dict, float]]:
        """Simple text search in entities"""
        results = []
        query_lower = query.lower()
        
        for entity_id, data in self.entity_index.items():
            text = data['text'].lower()
            if query_lower in text:
                # Simple relevance score based on position and length
                score = 1.0 if query_lower == text else 0.5
                results.append((entity_id, data, score))
        
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:limit]
    
    def get_stats(self) -> Dict:
        """Get graph statistics"""
        return {
            "num_entities": self.graph.number_of_nodes(),
            "num_relationships": self.graph.number_of_edges(),
            "relationship_types": len(self.relationship_types),
            "avg_degree": sum(dict(self.graph.degree()).values()) / max(self.graph.number_of_nodes(), 1)
        }
    
    def export_json(self, filepath: str):
        """Export graph to JSON"""
        data = {
            "nodes": [
                {
                    "id": node,
                    **self.graph.nodes[node]
                }
                for node in self.graph.nodes()
            ],
            "edges": [
                {
                    "source": u,
                    "target": v,
                    **self.graph.edges[u, v]
                }
                for u, v in self.graph.edges()
            ]
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def import_json(self, filepath: str):
        """Import graph from JSON"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        for node in data.get('nodes', []):
            node_id = node.pop('id')
            self.add_entity(node_id, node.get('text', ''), node.get('type', 'concept'), node.get('metadata'))
        
        for edge in data.get('edges', []):
            self.add_relationship(
                edge['source'],
                edge['target'],
                edge.get('relationship', 'related_to'),
                edge.get('weight', 1.0)
            )

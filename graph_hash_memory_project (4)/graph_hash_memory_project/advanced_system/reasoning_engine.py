"""
Multi-Hop Reasoning Engine - Traverse graph relationships to answer complex queries
"""
from typing import List, Dict, Optional, Tuple
from knowledge_graph import KnowledgeGraph

class ReasoningEngine:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        
    def single_hop_query(self, entity_id: str, rel_type: Optional[str] = None) -> List[Dict]:
        """Get directly connected entities"""
        neighbors = self.kg.get_neighbors(entity_id, rel_type)
        results = []
        
        for neighbor_id, relationship, node_data in neighbors:
            results.append({
                "entity_id": neighbor_id,
                "relationship": relationship,
                "text": node_data.get('text', ''),
                "type": node_data.get('type', ''),
                "hops": 1
            })
        
        return results
    
    def multi_hop_query(self, start_entity: str, max_hops: int = 3) -> List[Dict]:
        """Traverse multiple hops to gather related information"""
        visited = set()
        results = []
        current_level = [(start_entity, [], 0)]  # (entity_id, path, depth)
        
        while current_level and len(current_level) > 0:
            next_level = []
            
            for entity_id, path, depth in current_level:
                if entity_id in visited or depth >= max_hops:
                    continue
                
                visited.add(entity_id)
                entity_data = self.kg.get_entity(entity_id)
                
                if entity_data and depth > 0:  # Don't include start entity
                    results.append({
                        "entity_id": entity_id,
                        "text": entity_data.get('text', ''),
                        "type": entity_data.get('type', ''),
                        "path": path,
                        "hops": depth,
                        "score": 1.0 / (depth + 1)  # Closer = higher score
                    })
                
                # Get neighbors for next level
                neighbors = self.kg.get_neighbors(entity_id)
                for neighbor_id, relationship, _ in neighbors:
                    if neighbor_id not in visited:
                        new_path = path + [(entity_id, relationship, neighbor_id)]
                        next_level.append((neighbor_id, new_path, depth + 1))
            
            current_level = next_level
        
        # Sort by score (closer entities first)
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def find_connection(self, entity1: str, entity2: str, max_hops: int = 3) -> Optional[Dict]:
        """Find how two entities are connected"""
        path = self.kg.find_path(entity1, entity2, max_hops)
        
        if not path:
            return None
        
        # Build detailed path with relationships
        detailed_path = []
        for i in range(len(path) - 1):
            source = path[i]
            target = path[i + 1]
            edge_data = self.kg.graph.edges.get((source, target), {})
            relationship = edge_data.get('relationship', 'related_to')
            
            detailed_path.append({
                "from": source,
                "relationship": relationship,
                "to": target,
                "from_text": self.kg.get_entity(source).get('text', ''),
                "to_text": self.kg.get_entity(target).get('text', '')
            })
        
        return {
            "path": detailed_path,
            "hops": len(path) - 1,
            "entities": path
        }
    
    def explain_query(self, query_entity: str, result_entities: List[str]) -> List[Dict]:
        """Explain why certain entities were retrieved"""
        explanations = []
        
        for result_entity in result_entities:
            connection = self.find_connection(query_entity, result_entity)
            
            if connection:
                explanation = {
                    "result_entity": result_entity,
                    "reasoning_path": connection['path'],
                    "explanation": self._generate_explanation_text(connection['path']),
                    "confidence": 1.0 / (connection['hops'] + 1)
                }
                explanations.append(explanation)
        
        return explanations
    
    def _generate_explanation_text(self, path: List[Dict]) -> str:
        """Generate human-readable explanation from path"""
        if not path:
            return "Direct match"
        
        explanation_parts = []
        for step in path:
            explanation_parts.append(
                f"{step['from_text']} --[{step['relationship']}]--> {step['to_text']}"
            )
        
        return " → ".join(explanation_parts)
    
    def contextual_reasoning(self, entities: List[str], context: str = "") -> Dict:
        """Reason about multiple entities in context"""
        # Find common connections between entities
        if len(entities) < 2:
            return {"entities": entities, "connections": []}
        
        connections = []
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                connection = self.find_connection(entities[i], entities[j])
                if connection:
                    connections.append({
                        "entity1": entities[i],
                        "entity2": entities[j],
                        "connection": connection
                    })
        
        return {
            "entities": entities,
            "connections": connections,
            "context": context,
            "num_connections": len(connections)
        }

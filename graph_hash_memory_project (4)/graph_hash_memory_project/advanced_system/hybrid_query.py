"""
Hybrid Query System - Combines hash lookup, semantic search, and graph reasoning
"""
import time
from typing import List, Dict, Optional
from knowledge_graph import KnowledgeGraph
from hash_engine import HashEngine
from semantic_search import SemanticSearch
from reasoning_engine import ReasoningEngine

class HybridQuerySystem:
    def __init__(self):
        self.kg = KnowledgeGraph()
        self.hash_engine = HashEngine()
        self.semantic_search = None  # Lazy load
        self.reasoning_engine = ReasoningEngine(self.kg)
        self.query_history = []
        
    def load_knowledge_base(self, json_files: List[str]):
        """Load knowledge from JSON files"""
        for filepath in json_files:
            print(f"Loading {filepath}...")
            self.kg.import_json(filepath)
        
        # Index entities in hash engine
        print("Building hash index...")
        for entity_id, data in self.kg.entity_index.items():
            self.hash_engine.index_entity(entity_id, data['text'], data.get('metadata'))
        
        print(f"Loaded {self.kg.get_stats()['num_entities']} entities")
    
    def _init_semantic_search(self):
        """Lazy initialize semantic search (takes time to load model)"""
        if self.semantic_search is None:
            print("Initializing semantic search...")
            self.semantic_search = SemanticSearch()
            
            # Index all entities
            entities = [
                {"id": eid, "text": data['text'], "metadata": data.get('metadata')}
                for eid, data in self.kg.entity_index.items()
            ]
            self.semantic_search.batch_index(entities)
            print("Semantic search ready!")
    
    def query(self, query_text: str, top_k: int = 5, use_reasoning: bool = True) -> Dict:
        """
        Hybrid query with hash lookup, semantic search, and graph reasoning
        """
        start_time = time.time()
        results = []
        mode = "hybrid"
        reasoning_paths = []
        
        # Engineering trace for internal transparency
        trace = {
            "milestones": [],
            "hits": [],
            "misses": []
        }
        
        def add_trace(event: str):
            trace["milestones"].append({
                "event": event,
                "timestamp": round((time.time() - start_time) * 1000, 3)
            })

        add_trace("query_start")
        
        # Step 1: Try exact hash match (O(1))
        add_trace("hash_lookup_start")
        hash_result = self.hash_engine.lookup(query_text)
        if hash_result:
            results.append(hash_result)
            mode = "hash"
            trace["hits"].append("hash_engine")
            add_trace("hash_match_found")
            
            # If hash match found and reasoning enabled, get related entities
            if use_reasoning:
                add_trace("graph_reasoning_start")
                entity_id = hash_result['entity_id']
                related = self.reasoning_engine.multi_hop_query(entity_id, max_hops=2)
                for rel in related[:top_k-1]:
                    results.append({
                        **rel,
                        "mode": "graph_reasoning"
                    })
                add_trace("graph_reasoning_complete")
        else:
            trace["misses"].append("hash_engine")
            add_trace("hash_miss")
        
        # Step 2: If no hash match, use semantic search
        if not hash_result:
            add_trace("semantic_search_start")
            self._init_semantic_search()
            semantic_results = self.semantic_search.search(query_text, top_k=top_k)
            
            # Confidence Threshold: Only keep results that are actually relevant (score > 0.35)
            filtered_semantic = [r for r in semantic_results if r['score'] > 0.35]
            
            if filtered_semantic:
                results.extend(filtered_semantic)
                mode = "semantic"
                trace["hits"].append("semantic_search")
            else:
                trace["misses"].append("semantic_search")
                add_trace("low_confidence_discard")
            
            add_trace("semantic_search_complete")
            
            # Add graph reasoning for top semantic results
            if use_reasoning and filtered_semantic:
                add_trace("graph_reasoning_start")
                top_entity = filtered_semantic[0]['entity_id']
                related = self.reasoning_engine.multi_hop_query(top_entity, max_hops=1)
                for rel in related[:2]:  # Add top 2 related
                    if rel['entity_id'] not in [r.get('entity_id') for r in results]:
                        results.append({
                            **rel,
                            "mode": "graph_reasoning"
                        })
                add_trace("graph_reasoning_complete")
        
        # Step 3: Generate explanations for top results
        if use_reasoning and len(results) > 1:
            add_trace("explanation_generation_start")
            top_entity = results[0].get('entity_id')
            if top_entity:
                result_entities = [r.get('entity_id') for r in results[1:4] if r.get('entity_id')]
                reasoning_paths = self.reasoning_engine.explain_query(top_entity, result_entities)
            add_trace("explanation_generation_complete")
        
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # Convert to ms
        add_trace("query_complete")
        
        # Record query
        query_record = {
            "query": query_text,
            "mode": mode,
            "num_results": len(results),
            "latency_ms": latency,
            "timestamp": time.time()
        }
        self.query_history.append(query_record)
        
        # Calculate overall confidence
        overall_confidence = 0.0
        if mode == "hash":
            overall_confidence = 1.0
        elif results:
            overall_confidence = max([r.get('score', 0) for r in results])

        return {
            "query": query_text,
            "mode": mode,
            "results": results[:top_k],
            "confidence": round(overall_confidence, 2),
            "reasoning_paths": reasoning_paths,
            "latency_ms": round(latency, 2),
            "trace": trace,  # Return trace for engineering transparency
            "stats": {
                "hash_stats": self.hash_engine.get_stats(),
                "graph_stats": self.kg.get_stats()
            }
        }
    
    def get_entity_details(self, entity_id: str, depth: int = 1) -> Dict:
        """Get detailed information about an entity"""
        entity = self.kg.get_entity(entity_id)
        if not entity:
            return {"error": "Entity not found"}
        
        neighbors = self.kg.get_neighbors(entity_id)
        subgraph = self.kg.get_subgraph(entity_id, depth=depth)
        
        return {
            "entity_id": entity_id,
            "entity": entity,
            "neighbors": [
                {
                    "id": n_id,
                    "relationship": rel,
                    "text": n_data.get('text')
                }
                for n_id, rel, n_data in neighbors
            ],
            "subgraph_size": {
                "nodes": subgraph.number_of_nodes(),
                "edges": subgraph.number_of_edges()
            }
        }
    
    def find_connection(self, entity1_text: str, entity2_text: str) -> Dict:
        """Find how two concepts are connected"""
        # Find entities
        entities1 = self.kg.search_entities(entity1_text, limit=1)
        entities2 = self.kg.search_entities(entity2_text, limit=1)
        
        if not entities1 or not entities2:
            return {"error": "Entities not found"}
        
        entity1_id = entities1[0][0]
        entity2_id = entities2[0][0]
        
        connection = self.reasoning_engine.find_connection(entity1_id, entity2_id)
        
        if connection:
            return {
                "entity1": entity1_text,
                "entity2": entity2_text,
                "connection": connection,
                "found": True
            }
        else:
            return {
                "entity1": entity1_text,
                "entity2": entity2_text,
                "found": False,
                "message": "No connection found within 3 hops"
            }
    
    def get_statistics(self) -> Dict:
        """Get system statistics"""
        return {
            "knowledge_graph": self.kg.get_stats(),
            "hash_engine": self.hash_engine.get_stats(),
            "total_queries": len(self.query_history),
            "avg_latency_ms": sum(q['latency_ms'] for q in self.query_history) / len(self.query_history) if self.query_history else 0
        }

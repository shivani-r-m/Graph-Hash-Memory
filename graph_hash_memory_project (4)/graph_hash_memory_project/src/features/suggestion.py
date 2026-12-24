import json
import random

class QuerySuggestor:
    def __init__(self, graph_path="graph.json"):
        self.graph = {}
        self.load_graph(graph_path)

    def load_graph(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Build a simple adjacency list: {node_name: [neighbor_names]}
                for ent in data.get('entities', []):
                    name = ent.get('name')
                    if name not in self.graph:
                        self.graph[name] = []
                    
                    for edge in ent.get('edges', []):
                        dst = edge.get('dst')
                        if dst:
                            self.graph[name].append(dst)
                            # Add reverse edge for undirected traversal simulation
                            if dst not in self.graph:
                                self.graph[dst] = []
                            self.graph[dst].append(name)
        except FileNotFoundError:
            print(f"Warning: Graph file {path} not found. Suggestions will be limited.")

    def suggest_queries(self, current_nodes, top_k=3):
        """
        Suggest queries based on the neighbors of the current retrieved nodes.
        current_nodes: List of dicts with 'text' and 'cid' (where cid might be node name or ID).
        """
        suggestions = []
        seen = set()

        for node in current_nodes:
            # Assuming 'cid' or 'text' can be mapped to graph nodes. 
            # For this prototype, let's try to match text to node names or use CID if available.
            # A full implementation would need a proper mapping from text chunks to graph entities.
            
            # Placeholder logic: generating generic follow-ups
            text_snippet = node.get('text', '')[:50] + "..."
            
            suggestions.append(f"Tell me more about concepts related to: '{text_snippet}'")
            suggestions.append(f"What are the implications of: '{text_snippet}'?")
            
            # Graph-based suggestion (if we can match entity names)
            # In a real app, we'd extract entities from the text.
            # Here, we'll pick random nodes from the graph to simulate "exploration".
            if self.graph:
                 random_node = random.choice(list(self.graph.keys()))
                 suggestions.append(f"How is this connected to {random_node}?")

        # Shuffle and pick unique
        unique_suggestions = list(set(suggestions))
        random.shuffle(unique_suggestions)
        return unique_suggestions[:top_k]

# Singleton
query_suggestor = QuerySuggestor()

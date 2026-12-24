"""
Visualize Reasoning - Generates a visual map of the reasoning path for a query
"""
import matplotlib.pyplot as plt
import networkx as nx
import argparse
import os
from hybrid_query import HybridQuerySystem

def visualize_path(query_text):
    print(f"🔍 Visualizing reasoning for: '{query_text}'")
    
    system = HybridQuerySystem()
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    knowledge_files = [
        os.path.join(data_dir, "computer_science.json"),
        os.path.join(data_dir, "healthcare.json"),
        os.path.join(data_dir, "education.json")
    ]
    system.load_knowledge_base(knowledge_files)
    
    # Perform query
    response = system.query(query_text, use_reasoning=True)
    
    if not response['results']:
        print("No results found to visualize.")
        return

    # Create graph for visualization
    G = nx.DiGraph()
    
    # Add nodes and edges from reasoning paths
    colors = []
    node_labels = {}
    
    # Main query node
    G.add_node("query", label=f"QUERY: {query_text[:20]}...")
    colors.append('#ff3366') # Bright pink for query
    
    for i, path in enumerate(response.get('reasoning_paths', [])):
        result_id = path['result_entity']
        G.add_edge("query", result_id, label="matched")
        
        # Add labels
        node_labels[result_id] = result_id
        
    # Add nodes from results
    for res in response['results']:
        eid = res['entity_id']
        if eid not in G:
            G.add_node(eid)
        
        node_labels[eid] = f"{eid}\n({res['mode']})"
    
    # Draw the graph
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, k=0.5)
    
    nx.draw_networkx_nodes(G, pos, node_size=3000, node_color='#00ccff', alpha=0.8)
    nx.draw_networkx_edges(G, pos, width=2, edge_color='#cccccc', arrowsize=20)
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=10, font_weight='bold')
    
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
    
    plt.title(f"Reasoning Pathway for Query: {query_text}", fontsize=14)
    plt.axis('off')
    
    output_file = "reasoning_path.png"
    plt.savefig(output_file)
    print(f"✅ Reasoning visualization saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, default="computer networks", help="Query to visualize")
    args = parser.parse_args()
    
    visualize_path(args.query)

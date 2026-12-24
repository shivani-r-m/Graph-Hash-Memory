# src/build_graph.py
import networkx as nx
import matplotlib.pyplot as plt

def build_graph():
    G = nx.Graph()

    # Example nodes
    G.add_node("n1", text="Graph theory is used in computer networks.", type="Claim")
    G.add_node("n2", text="Hashing enables fast lookup of information.", type="Claim")
    G.add_node("n3", text="Routing can be modeled as shortest paths on graphs.", type="Evidence")

    # Example edges (relationships between nodes)
    G.add_edge("n1", "n3", relation="supported_by")
    G.add_edge("n1", "n2", relation="related_to")

    return G

def visualize_graph(G, out_path="graph.png"):
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_color="#87CEFA", node_size=1500, font_size=9)

    # Draw edge labels
    edge_labels = nx.get_edge_attributes(G, "relation")
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)

    plt.tight_layout()
    plt.savefig(out_path)
    print(f"Saved graph visualization to {out_path}")

if __name__ == "__main__":
    G = build_graph()
    visualize_graph(G)
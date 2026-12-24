"""
visualize_graph.py
Reads graph JSON saved by the C program and plots it.
Usage:
  python visualize_graph.py graph.json output.png
"""
import sys, json
import networkx as nx
import matplotlib.pyplot as plt

def load_graph(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        data = json.load(f)
    G = nx.DiGraph()
    for ent in data.get('entities', []):
        name = ent.get('name')
        G.add_node(name)
        for ed in ent.get('edges', []):
            rel = ed.get('rel')
            dst = ed.get('dst')
            G.add_edge(name, dst, label=rel)
    return G

def draw(G, outpng):
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(8,6))
    nx.draw(G, pos, with_labels=True, node_size=1200, node_color="#88CCFF", font_size=10)
    labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_color='black')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(outpng, dpi=200)
    print("Saved", outpng)

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python visualize_graph.py graph.json out.png")
        sys.exit(1)
    G = load_graph(sys.argv[1])
    draw(G, sys.argv[2])

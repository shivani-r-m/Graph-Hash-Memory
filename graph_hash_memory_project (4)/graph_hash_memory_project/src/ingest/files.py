import os
from src.graph.schema import Node
from src.retrieve.pipeline import add_node

def load_files(data_dir="data/raw"):
    for fname in os.listdir(data_dir):
        path = os.path.join(data_dir, fname)
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                text = line.strip()
                if text:
                    node = Node(
                        cid=f"{fname}_{i}",
                        type="Claim",
                        text=text
                    )
                    add_node(node)
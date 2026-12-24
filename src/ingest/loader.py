
from src.graph.schema import Node
from src.retrieve.pipeline import add_node

def load_demo():
    docs = [
        ("The Earth revolves around the Sun.", "Claim"),
        ("Copernicus proposed heliocentrism.", "Evidence"),
        ("The Moon orbits the Earth.", "Claim"),
    ]
    for text, ntype in docs:
        node = Node(
            cid=text.lower().replace(" ", "_"),
            type=ntype,
            text=text
        )
        add_node(node)
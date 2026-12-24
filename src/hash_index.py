# src/hash_index.py
import hashlib, json

def text_hash(text: str) -> str:
    """Generate SHA-256 hash for a given text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def build_hash_index(nodes):
    """Build hash index mapping text → node ID."""
    index = {}
    for n in nodes:
        h = text_hash(n["text"])
        index[h] = n["cid"]
    # Save to JSON file
    with open("hash_index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)
    print("Saved hash index to hash_index.json")
    return index

if __name__ == "__main__":
    # Example nodes (replace with your ingested nodes later)
    nodes = [
        {"cid": "n1", "text": "Graph theory is used in computer networks."},
        {"cid": "n2", "text": "Hashing enables fast lookup of information."},
        {"cid": "n3", "text": "Routing can be modeled as shortest paths on graphs."},
    ]
    build_hash_index(nodes)
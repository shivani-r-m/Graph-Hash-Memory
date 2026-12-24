# src/app.py
from fastapi import FastAPI, Query
from .query_engine import hybrid_retrieve

app = FastAPI(title="Graph+Hash Memory API")

# Example nodes (replace with ingested dataset later)
NODES = [
    {"cid": "n1", "text": "Graph theory is used in computer networks."},
    {"cid": "n2", "text": "Hashing enables fast lookup of information."},
    {"cid": "n3", "text": "Routing can be modeled as shortest paths on graphs."},
]

@app.get("/")
def root():
    return {"message": "Welcome to Graph+Hash Memory API"}

@app.get("/search")
def search(query: str = Query(..., description="Your search query")):
    results = hybrid_retrieve(query, NODES, top_k=3)
    return {"query": query, "results": results}
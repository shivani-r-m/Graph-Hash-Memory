from fastapi import FastAPI
from src.retrieve.pipeline import retrieve
from src.ingest.files import load_files
from src.generate.writer import compose_answer

app = FastAPI()

# Load your dataset on startup
load_files()

@app.get("/")
def home():
    return {"message": "Graph+Hash Memory QA is running!"}

@app.get("/chat")
def chat(q: str, k: int = 5):
    nodes = retrieve(q, top_k=k)
    contexts = [n.text for n in nodes]
    answer = compose_answer(q, contexts)
    sources = [{"cid": getattr(n, "cid", None), "type": getattr(n, "type", None), "text": n.text} for n in nodes]
    return {
        "question": q,
        "answer": answer,
        "sources": sources
    }
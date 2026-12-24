# Graph+Hash Memory API

A full-stack context-aware memory system combining a **FastAPI backend** (Semantic Search + Graph) with a **React frontend** (D3 Visualization + Modern UI).

## Quick Start

### 1. Start Backend
```bash
cd backend
# Install dependencies
pip install -r requirements.txt
# Run server
uvicorn app.main:app --reload --port 8000
```
Backend API will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 2. Start Frontend
```bash
cd frontend
# Install dependencies
npm install
# Run dev server
npm run dev -- --host --port 8080
```
Frontend Dashboard will be available at [http://localhost:8080](http://localhost:8080).

**Note:** If port 8080 is busy, Vite will automatically switch to the next available port (e.g., 8081). Check the terminal output.

## Features
-   **Semantic Search:** Retrieve nodes based on meaning using embeddings.
-   **Graph Visualization:** Interactive D3.js force-directed graph.
-   **LLM Reasoning:** "Reason with AI" to generate insights from search results.
-   **Hash-Indexed Caching:** High-performance caching for frequent queries.
-   **Contribution:** Add new nodes/edges directly from the UI.
-   **Export/Import:** Save and load full graph state.

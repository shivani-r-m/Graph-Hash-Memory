# Graph+Hash Memory

A full-stack, context-aware memory system that combines a **knowledge graph**, **semantic search** and **hash-indexed caching**, with a FastAPI backend and a React frontend.

## Overview

Knowledge is stored as a directed graph: each node is a concept and each edge is a named relationship. Queries are matched by meaning using sentence embeddings, and repeated queries are served from a SHA-256 hash cache.

The bundled demo graph covers three connected domains: **Education**, **Healthcare** and **Computer Science**.

## Features

- **Semantic search** using the `all-MiniLM-L6-v2` sentence-transformer model
- **Hash-indexed caching** with hit/miss statistics and FIFO eviction (up to 1000 entries)
- **2D and 3D graph visualization**
- **Graph exploration:** shortest path, neighbors and connected clusters
- **Connection suggestions** based on semantic similarity
- **Graph editing:** add nodes and edges, delete nodes
- **Export and import** of graph data as JSON
- **Analytics dashboard**

## Architecture

```
React UI  ──►  FastAPI  ──►  Hash cache ──(miss)──►  Semantic search
                  │
                  └──►  NetworkX graph  ──►  data/graph.json
```

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Uvicorn, NetworkX, sentence-transformers |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Zustand |
| Visualization | D3.js, react-force-graph-3d, Three.js |
| Storage | Local JSON file |

## Project Structure

```
├── backend/            FastAPI application
│   ├── app/api/        API routes
│   ├── app/core/       Graph, search and cache logic
│   ├── app/models/     Request and response schemas
│   └── data/           Graph data
├── frontend/           React + TypeScript app
├── src/                Python prototype modules
├── advanced_system/    CLI tools, demos and benchmarks
├── eval/               Evaluation script
├── data/raw/           Sample text data
├── graph_hash_memory.c C implementation of the core idea
└── run_all.bat         Starts backend and frontend (Windows)
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 20.19+ or 22.12+
- npm

### 1. Clone

```bash
git clone https://github.com/shivani-r-m/Graph-Hash-Memory.git
cd Graph-Hash-Memory
```

### 2. Start the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

The first run downloads the embedding model, so it needs an internet connection.

### 3. Start the frontend

In a second terminal, from the project root:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

On Windows, after installing dependencies, you can also run `run_all.bat`.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/search?query=` | Semantic search (cached) |
| GET | `/graph` | Full graph |
| POST | `/nodes` | Add a node |
| DELETE | `/nodes/{node_id}` | Delete a node |
| POST | `/edges` | Add an edge |
| GET | `/neighbors/{node_id}` | Incoming and outgoing connections |
| GET | `/path?source=&target=` | Shortest path between two nodes |
| GET | `/clusters` | Connected components |
| GET | `/suggest?node_id=` | Suggested connections |
| GET | `/stats` | Cache statistics |
| POST | `/cache/clear` | Clear the cache |
| POST | `/reason` | Reasoning summary (placeholder) |
| GET | `/export` | Export the graph |
| POST | `/import` | Import a graph |

## Limitations and Future Work

- `/reason` returns a templated response; LLM integration is planned
- The cache is in memory and resets when the server restarts
- The cache is not cleared automatically when the graph changes
- JSON storage could be replaced with a graph database for larger data

## Author

**Shivani R M** ([@shivani-r-m](https://github.com/shivani-r-m))

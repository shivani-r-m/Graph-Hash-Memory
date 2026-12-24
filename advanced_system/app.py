"""
FastAPI Web Application - Interactive interface for the hybrid query system
"""
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import os
from hybrid_query import HybridQuerySystem

# Initialize FastAPI app
app = FastAPI(
    title="Advanced Graph-Based Knowledge Memory System",
    description="Hybrid retrieval with hash indexing, semantic search, and multi-hop reasoning",
    version="2.0"
)

# Initialize hybrid query system
print("=" * 60)
print("INITIALIZING ADVANCED GRAPH MEMORY SYSTEM")
print("=" * 60)

query_system = HybridQuerySystem()

# Load knowledge bases
data_dir = os.path.join(os.path.dirname(__file__), "data")
knowledge_files = [
    os.path.join(data_dir, "computer_science.json"),
    os.path.join(data_dir, "healthcare.json"),
    os.path.join(data_dir, "education.json")
]

query_system.load_knowledge_base(knowledge_files)

print("=" * 60)
print("SYSTEM READY!")
print(f"Total entities: {query_system.kg.get_stats()['num_entities']}")
print(f"Total relationships: {query_system.kg.get_stats()['num_relationships']}")
print("=" * 60)

# API Endpoints

@app.get("/", response_class=HTMLResponse)
async def root():
    """Welcome page with system info"""
    stats = query_system.get_statistics()
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Advanced Graph Memory System</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 40px 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }}
            .container {{
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            }}
            h1 {{
                font-size: 2.5em;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }}
            .subtitle {{
                font-size: 1.2em;
                opacity: 0.9;
                margin-bottom: 30px;
            }}
            .stats {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin: 30px 0;
            }}
            .stat-card {{
                background: rgba(255, 255, 255, 0.2);
                padding: 20px;
                border-radius: 15px;
                text-align: center;
            }}
            .stat-number {{
                font-size: 2.5em;
                font-weight: bold;
                display: block;
                margin-bottom: 5px;
            }}
            .stat-label {{
                font-size: 0.9em;
                opacity: 0.9;
            }}
            .feature {{
                background: rgba(255, 255, 255, 0.15);
                padding: 15px;
                border-radius: 10px;
                margin: 10px 0;
            }}
            .endpoint {{
                background: rgba(0, 0, 0, 0.2);
                padding: 15px;
                border-radius: 10px;
                margin: 10px 0;
                font-family: monospace;
            }}
            a {{
                color: #ffd700;
                text-decoration: none;
                font-weight: bold;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            .btn {{
                display: inline-block;
                background: rgba(255, 255, 255, 0.3);
                padding: 15px 30px;
                border-radius: 10px;
                margin: 10px 5px;
                transition: all 0.3s;
            }}
            .btn:hover {{
                background: rgba(255, 255, 255, 0.5);
                transform: translateY(-2px);
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧠 Advanced Graph Memory System</h1>
            <div class="subtitle">Hybrid Knowledge Retrieval with Hash Indexing & Multi-Hop Reasoning</div>
            
            <div class="stats">
                <div class="stat-card">
                    <span class="stat-number">{stats['knowledge_graph']['num_entities']}</span>
                    <span class="stat-label">Knowledge Entities</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['knowledge_graph']['num_relationships']}</span>
                    <span class="stat-label">Relationships</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['total_queries']}</span>
                    <span class="stat-label">Total Queries</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['hash_engine']['hit_rate']}</span>
                    <span class="stat-label">Hash Hit Rate</span>
                </div>
            </div>
            
            <h2>✨ Key Features</h2>
            <div class="feature">⚡ <strong>O(1) Hash Lookup</strong> - Instant exact match retrieval</div>
            <div class="feature">🧠 <strong>Semantic Search</strong> - AI-powered meaning understanding</div>
            <div class="feature">🔗 <strong>Multi-Hop Reasoning</strong> - Traverse relationship graphs</div>
            <div class="feature">📊 <strong>Explainable AI</strong> - Visual reasoning paths</div>
            <div class="feature">🌐 <strong>Multi-Domain</strong> - CS, Healthcare, Education knowledge</div>
            
            <h2>🚀 Try It Out</h2>
            <div class="btn">
                <a href="/docs">📖 Interactive API Docs</a>
            </div>
            <div class="btn">
                <a href="/search?query=What%20is%20hashing">🔍 Example Search</a>
            </div>
            <div class="btn">
                <a href="/stats">📊 System Statistics</a>
            </div>
            
            <h2>📡 API Endpoints</h2>
            <div class="endpoint">
                <strong>GET /search?query=your_question</strong><br>
                Hybrid search with reasoning
            </div>
            <div class="endpoint">
                <strong>GET /entity/&lt;entity_id&gt;</strong><br>
                Get detailed entity information
            </div>
            <div class="endpoint">
                <strong>GET /connect?entity1=X&entity2=Y</strong><br>
                Find connection between concepts
            </div>
            <div class="endpoint">
                <strong>GET /stats</strong><br>
                System performance statistics
            </div>
            
            <div style="margin-top: 40px; text-align: center; opacity: 0.8;">
                <p>Master's Level Project - Phase 1</p>
                <p>Team: Shivani R M, Nandini B C, Ganesha</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/search")
async def search(
    query: str = Query(..., description="Search query"),
    top_k: int = Query(5, description="Number of results"),
    reasoning: bool = Query(True, description="Enable multi-hop reasoning")
):
    """
    Hybrid search with hash lookup, semantic search, and graph reasoning
    """
    try:
        result = query_system.query(query, top_k=top_k, use_reasoning=reasoning)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/entity/{entity_id}")
async def get_entity(entity_id: str, depth: int = Query(1, description="Subgraph depth")):
    """
    Get detailed information about a specific entity
    """
    result = query_system.get_entity_details(entity_id, depth=depth)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.get("/connect")
async def find_connection(
    entity1: str = Query(..., description="First concept"),
    entity2: str = Query(..., description="Second concept")
):
    """
    Find how two concepts are connected in the knowledge graph
    """
    result = query_system.find_connection(entity1, entity2)
    return result

@app.get("/stats")
async def get_stats():
    """
    Get system statistics and performance metrics
    """
    return query_system.get_statistics()

@app.get("/domains")
async def get_domains():
    """
    List available knowledge domains
    """
    domains = {}
    for entity_id, data in query_system.kg.entity_index.items():
        domain = data.get('metadata', {}).get('domain', 'unknown')
        if domain not in domains:
            domains[domain] = 0
        domains[domain] += 1
    
    return {
        "domains": domains,
        "total_entities": sum(domains.values())
    }

if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting server on http://127.0.0.1:8000")
    print("📖 API docs at http://127.0.0.1:8000/docs")
    print("🔍 Try: http://127.0.0.1:8000/search?query=What%20is%20hashing\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)

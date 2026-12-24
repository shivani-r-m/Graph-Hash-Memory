from fastapi import APIRouter, HTTPException
from app.models import schemas
from app.core.search import search_engine
from app.core.graph import graph_manager
from app.core.cache import query_cache
from typing import List
import time
import json
import networkx as nx
from app.core.config import config

router = APIRouter()

@router.get("/search", response_model=schemas.SearchResponse)
def search(query: str):
    cached = query_cache.get(query)
    if cached:
        return {"query": query, "results": cached}
    results = search_engine.search(query)
    query_cache.set(query, results)
    return {"query": query, "results": results}

@router.get("/graph", response_model=schemas.GraphData)
def get_graph():
    return graph_manager.get_graph_data()

@router.post("/nodes", status_code=201)
def add_node(node: schemas.NodeCreate):
    try:
        graph_manager.add_node(node.cid, node.text, node.metadata)
        return {"message": "Node added successfully", "cid": node.cid}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/edges", status_code=201)
def add_edge(edge: schemas.EdgeCreate):
    try:
        graph_manager.add_edge(edge.source, edge.target, edge.relation)
        return {"message": "Edge added successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats", response_model=schemas.StatsResponse)
def get_stats():
    return query_cache.get_stats()

@router.post("/cache/clear")
def clear_cache():
    query_cache.clear()
    return {"message": "Cache cleared"}

@router.post("/reason", response_model=schemas.ReasoningResponse)
def generate_reasoning(req: schemas.ReasoningRequest):
    context = ", ".join(req.context_nodes)
    reasoning = (
        f"Based on the analysis of '{req.query}', and considering the context: [{context}], "
        "we can infer that the graph structure supports the query by linking foundational concepts "
        "to their practical applications. The semantic similarity scores indicate strong relevance."
    )
    time.sleep(1.5)
    return {"reasoning": reasoning}

@router.get("/export")
def export_graph():
    return graph_manager.get_graph_data()

@router.post("/import")
def import_graph(data: schemas.GraphData):
    try:
        graph_manager.graph.clear()
        for node in data.nodes:
            graph_manager.add_node(node.cid, node.text, node.dict(exclude={'cid', 'text'}))
        for link in data.links:
            graph_manager.add_edge(link.source, link.target, link.label)
        return {"message": "Graph imported successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ──────────────────────────────────────────────
#  NEW FEATURE ENDPOINTS
# ──────────────────────────────────────────────

@router.get("/path")
def find_path(source: str, target: str):
    """Find shortest path between two nodes."""
    g = graph_manager.graph
    if source not in g or target not in g:
        raise HTTPException(status_code=404, detail="One or both nodes not found")
    try:
        # Use undirected view for path finding
        path = nx.shortest_path(g.to_undirected(), source, target)
        path_nodes = []
        for nid in path:
            data = g.nodes[nid]
            path_nodes.append({"id": nid, "text": data.get("text", "")})
        # Collect edges along path
        path_edges = []
        for i in range(len(path) - 1):
            edge_data = g.edges.get((path[i], path[i+1]), {})
            if not edge_data:
                edge_data = g.edges.get((path[i+1], path[i]), {})
            path_edges.append({
                "source": path[i],
                "target": path[i+1],
                "label": edge_data.get("label", "connected")
            })
        return {"path": path, "nodes": path_nodes, "edges": path_edges, "length": len(path) - 1}
    except nx.NetworkXNoPath:
        return {"path": [], "nodes": [], "edges": [], "length": -1}

@router.get("/neighbors/{node_id}")
def get_neighbors(node_id: str):
    """Get all neighbors and their details for a node."""
    g = graph_manager.graph
    if node_id not in g:
        raise HTTPException(status_code=404, detail="Node not found")

    node_data = g.nodes[node_id]
    # Get all connections (both directions)
    incoming = []
    outgoing = []
    for pred in g.predecessors(node_id):
        edge = g.edges[pred, node_id]
        incoming.append({
            "id": pred,
            "text": g.nodes[pred].get("text", ""),
            "relation": edge.get("label", "connected")
        })
    for succ in g.successors(node_id):
        edge = g.edges[node_id, succ]
        outgoing.append({
            "id": succ,
            "text": g.nodes[succ].get("text", ""),
            "relation": edge.get("label", "connected")
        })

    return {
        "node": {"id": node_id, "text": node_data.get("text", ""), "type": node_data.get("type", "concept")},
        "incoming": incoming,
        "outgoing": outgoing,
        "degree": g.degree(node_id)
    }

@router.get("/clusters")
def get_clusters():
    """Detect communities/clusters in the graph."""
    g = graph_manager.graph
    if g.number_of_nodes() == 0:
        return {"clusters": []}

    undirected = g.to_undirected()
    # Use connected components as clusters
    components = list(nx.connected_components(undirected))

    clusters = []
    colors = ["#6366f1", "#22d3ee", "#34d399", "#fbbf24", "#fb7185", "#a78bfa", "#f97316"]
    for i, component in enumerate(components):
        cluster_nodes = []
        for nid in component:
            data = g.nodes[nid]
            cluster_nodes.append({"id": nid, "text": data.get("text", "")})
        clusters.append({
            "id": i,
            "color": colors[i % len(colors)],
            "nodes": cluster_nodes,
            "size": len(cluster_nodes)
        })

    return {"clusters": clusters, "total_clusters": len(clusters)}

@router.delete("/nodes/{node_id}")
def delete_node(node_id: str):
    """Delete a node and its edges."""
    g = graph_manager.graph
    if node_id not in g:
        raise HTTPException(status_code=404, detail="Node not found")
    g.remove_node(node_id)
    graph_manager.save_graph()
    graph_manager._sync_search_engine()
    return {"message": f"Node {node_id} deleted"}

@router.get("/suggest")
def suggest_connections(node_id: str):
    """Suggest potential connections using semantic similarity."""
    g = graph_manager.graph
    if node_id not in g:
        raise HTTPException(status_code=404, detail="Node not found")

    node_text = g.nodes[node_id].get("text", "")
    if not node_text:
        return {"suggestions": []}

    # Search for similar nodes
    results = search_engine.search(node_text)
    existing_neighbors = set(g.predecessors(node_id)) | set(g.successors(node_id)) | {node_id}

    suggestions = []
    for r in results:
        if r["cid"] not in existing_neighbors and r["score"] > 0.1:
            suggestions.append({
                "id": r["cid"],
                "text": r["text"],
                "similarity": round(r["score"], 3)
            })

    return {"node_id": node_id, "suggestions": suggestions[:5]}

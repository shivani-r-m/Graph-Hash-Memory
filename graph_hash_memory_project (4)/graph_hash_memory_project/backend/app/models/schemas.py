from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class SearchResult(BaseModel):
    mode: str
    cid: str
    text: str
    score: float
    wiki_url: Optional[str] = None
    type: Optional[str] = "concept"

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]

class NodeCreate(BaseModel):
    cid: str
    text: str
    type: str = "concept"
    wiki_url: Optional[str] = None
    metadata: Dict[str, Any] = {}

class EdgeCreate(BaseModel):
    source: str
    target: str
    relation: str

class GraphNode(BaseModel):
    id: str
    text: Optional[str] = ""
    type: Optional[str] = "concept"
    cid: Optional[str] = None
    wiki_url: Optional[str] = None
    # Allow extra fields
    class Config:
        extra = "allow"

class GraphLink(BaseModel):
    source: str
    target: str
    label: Optional[str] = None

class GraphData(BaseModel):
    nodes: List[GraphNode]
    links: List[GraphLink]

class StatsResponse(BaseModel):
    hits: int
    misses: int
    total_queries: int
    hit_rate: float
    cache_size: int

class ReasoningRequest(BaseModel):
    query: str
    context_nodes: List[str]

class ReasoningResponse(BaseModel):
    reasoning: str

class ExportData(BaseModel):
    nodes: List[GraphNode]
    links: List[GraphLink]


from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Node:
    cid: str              # content hash ID
    type: str             # "Entity" | "Claim" | "Evidence"
    text: str             # normalized text
    provenance: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5

@dataclass
class Edge:
    src: str              # source node CID
    dst: str              # destination node CID
    type: str             # "Supports" | "Refutes" | "Relates_to" | "Cites"
    attrs: Dict[str, Any] = field(default_factory=dict)

    from dataclasses import dataclass

@dataclass
class Node:
    cid: str
    type: str
    text: str
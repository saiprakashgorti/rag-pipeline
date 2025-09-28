from dataclasses import dataclass, field
from typing import Any, Dict, Optional

@dataclass
class Document:
    id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
@dataclass
class Chunk:
    id: str
    document_id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
@dataclass
class SearchResult:
    chunk: Chunk
    score: float
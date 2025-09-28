from typing import Sequence, Optional, Dict, Any, List, Protocol
from src.utils.types import Chunk, SearchResult


class VectorStore(Protocol):
    def add(self, chunks: Sequence[Chunk], embeddings: Sequence[Sequence[float]]) -> None:
        ...
        
    def query(self, query_embedding: Sequence[float], k: int = 5, where: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        ...
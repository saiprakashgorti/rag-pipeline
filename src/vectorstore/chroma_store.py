from typing import Sequence, Optional, Dict, Any, List
from src.vectorstore.base import VectorStore
from src.utils.types import Chunk, SearchResult
import chromadb
from src.settings import settings


class ChromaStore(VectorStore):
    def __init__(self, collection_name: str = "default", persist_path: Optional[str] = None):
        path = persist_path or settings.chroma_path
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(collection_name)
        
    def add(self, chunks: Sequence[Chunk], embeddings: Sequence[Sequence[float]]) -> None:
        if not chunks:
            return
        
        ids = [chunk.id for chunk in chunks]
        docs = [chunk.text for chunk in chunks]
        metadatas = [{
            **chunk.metadata, 
            "document_id": chunk.document_id, 
            "chunk_id": chunk.id
            } for chunk in chunks]
        self.collection.add(ids=ids, documents=docs, metadatas=metadatas, embeddings=list(embeddings))
        
    def query(self, query_embedding: Sequence[float], k: int = 5, where: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        chroma_where = None if not where else where
        query_result = self.collection.query(
            query_embeddings=[list(query_embedding)],
            n_results=k,
            where=chroma_where,
        )
        # chroma returns lists per query; we have only one query here
        ids = query_result.get("ids", [[]])[0]
        docs = query_result.get("documents", [[]])[0]
        metas = query_result.get("metadatas", [[]])[0]
        dists = query_result.get("distances", [[]])[0] or query_result.get("embeddings", [])
        results: List[SearchResult] = []
        for i in range(len(ids)):
            c = Chunk(
                id=ids[i],
                document_id=metas[i].get("document_id", ""),
                text=docs[i],
                metadata=metas[i] or {},
            )
            # convert distance to similarity if needed; for cosine, smaller is closer.
            score = float(1.0 - (dists[i] if isinstance(dists[i], (int, float)) else 0.0))
            results.append(SearchResult(chunk=c, score=score))
        return results

from sentence_transformers import SentenceTransformer
from src.embeddings.base import EmbeddingsProvider
from typing import List, Optional, Iterable, Sequence

class STEmbeddings(EmbeddingsProvider):
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model: Optional[SentenceTransformer] = None
        
    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model
    
    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        if not texts:
            return []
        
        clean = [t if isinstance(t, str) else "" for t in list(texts)]
        
        vectors = self.model.encode(
            clean,
            show_progress_bar=False,
            batch_size=32,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        
        return [v.tolist() for v in vectors]

    def embed_chunks(self, chunks_texts: Sequence[str]) -> List[List[float]]:
        return self.embed_texts(chunks_texts)

    def embed_query(self, text: str) -> List[float]:
        vectors = self.embed_texts([text])
        return vectors[0] if vectors else []
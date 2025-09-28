from typing import Sequence, List, Protocol

class EmbeddingsProvider(Protocol):
    def embed_texts(self, text: Sequence[str]) -> List[List[float]]:
        ...
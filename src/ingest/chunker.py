from typing import List
import spacy
from src.utils.types import Document, Chunk

_NLP = None

def _get_nlp():
    global _NLP
    if _NLP is None:
        nlp = spacy.blank("en")
        nlp.add_pipe("sentencizer")
        _NLP = nlp
    return _NLP


def chunk_by_sentences(doc: Document) -> List[Chunk]:
    """
    Simplest sentence chunker:
    - One sentence = one chunk
    - No overlap, no size targeting
    """
    nlp = _get_nlp()
    sents = [s.text.strip() for s in nlp(doc.text).sents if s.text.strip()]
    chunks: List[Chunk] = []
    for idx, s in enumerate(sents):
        chunks.append(
            Chunk(
                id=f"{doc.id}::sent-{idx}",
                document_id=doc.id,
                text=s,
                metadata={**doc.metadata, "chunk_index": idx, "chunk_type": "sentence"},
            )
        )
    return chunks
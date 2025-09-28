import typer
from typing import List
from pathlib import Path
from src.ingest.loader import load_directory
from src.ingest.chunker import chunk_by_sentences
from src.embeddings.open_source import STEmbeddings
from src.vectorstore.chroma_store import ChromaStore
from gensim.models import Word2Vec

from src.settings import settings

app = typer.Typer(help="AI Document Search")

@app.command()
def ingest(input_path: str):
    # load documents
    p = Path(input_path)
    docs = load_directory(p)
    
    if not docs:
        typer.echo(f"No documents found in {input_path}")
        return
    else:
        typer.echo(f"Loaded {len(docs)} documents from {input_path}")
    # chunk documents   
    chunks = []
    for doc in docs:
        chunks.extend(chunk_by_sentences(doc))
    if chunks:
        typer.echo(f"Chunked {len(docs)} documents into {len(chunks)} chunks")
    else:
        typer.echo(f"No chunks found in {input_path}")
        return
    
    # embed chunks
    embedder = STEmbeddings()
    typer.echo(f"Embedding {len(chunks)} chunks")
    vectors = embedder.embed_chunks(c.text for c in chunks)

    # store chunks and embeddings in vector store
    typer.echo(f"Storing {len(chunks)} chunks in vector store")
    vector_store = ChromaStore()
    vector_store.add(chunks, vectors)
    typer.echo(f"Stored {len(chunks)} chunks in vector store")
    typer.echo(f"Ingested {len(chunks)} chunks from {input_path}")
    
@app.command()
def query(text: str, k: int = 5):
    embedder = STEmbeddings()
    vector_store = ChromaStore()
    query_vector = embedder.embed_query(text)
    results = vector_store.query(query_vector, k)
    typer.echo(f"Query: {text}")
    typer.echo(f"Results: {results}")
    
    for i, result in enumerate(results, 1):
        typer.echo(f"{i}. {result.chunk.text}")
        name = result.chunk.metadata.get("name", "Unknown")
        typer.echo(f"  {name}")
        typer.echo(f"  Score: {result.score}")
        typer.echo(f"  Document: {name}")
        typer.echo(f"  Chunk Index: {result.chunk.metadata.get('chunk_index', 'Unknown')}")

        preview = result.chunk.text[:100] + "..." if len(result.chunk.text) > 100 else result.chunk.text
        typer.echo(f"  Preview: {preview}")
        
if __name__ == "__main__": 
    app()   